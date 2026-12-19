# Arcade contract: does every card have the standard arcade architecture? (report for Yash)

**From:** a Claude session for Yash, 2026-12-13; the counts were run again on 2026-12-19 with `bleeding-edge`
merged in. **Branch:** `claude/gifted-lovelace-i8i86f` (pull request 2973 into `bleeding-edge` was opened on 2026-12-19;
written on `claude/arcade-fidelity-s1-contract`, merged there).
**Status:** a static checker, run on all 91 listed cards in a few seconds with no Unity. **Nothing here was run in
the Unity editor**: the checker reads the shipped YAML and C#, it does not load a scene or play a match.

Yash asked (2026-12-13): "Go through every single arcade game and make sure they all are using the good architecture
of having the game config panels, the scoreboards, the results, the domain selections, all these basic things ... in
future, whenever we make another 100 arcade mini games, we should be able to get fast testing results, headless."
This is the static third of that work. The other two: the launch matrix (what the configure panel shows is what
reaches the launch data, the spawn and the scoreboard; `ARCADE_LAUNCH_FIDELITY.md`) and real play (each game played
from its real configure panel to the end screen; `ARCADE_REALPLAY_FIDELITY.md`). One command runs all three:
`python3 Tools/Build/arcade_fidelity.py` (`Docs/claude/TESTING_AND_CI.md`).

## 1. In one minute

- `python3 Tools/Build/check_arcade_contract.py` checks **91 cards** (87 on the Arcade roster, 4 on the Arena roster)
  against 20 contract items of its own, plus which configure panel it opens on, and checks the menu's
  three configure panels once (the `(menu)` row) and prints one row a card. A new card is covered the day it is listed: there is no per-game
  code. Every rule is derived from the card, its scene, the shared prefabs and the C# class hierarchy.
- **86 cards have no finding at all.** The 90 game scenes are the same shape: one controller, the AI spawner, one
  instance of the shared `CORE/GameCanvas.prefab` carrying only Unity's ten default root overrides, a turn monitor
  list that matches the scene, a scoring rule.
- **1 defect fixed:** the Joust card said higher-is-better while its scoring rule and controller say lower-is-better.
- **18 accepted exceptions**, all the Maelstrom card (a tournament hub, not a game scene).
- **15 known open findings in 5 baseline lines:** four older scenes without the cell, flora and fauna network
  syncs, and one platform-wide switch that names 3 lower-is-better modes where 66 cards score that way. Section 5
  says what each needs.
- These two counts read 17 and 11 on 2026-12-13. `bleeding-edge` then gained `FaunaPopulationSync` (the ecology
  sync's fauna stream, pull request 2964, merged 2026-12-19) on the 86 listed scenes that already had the cell and
  flora syncs, so each of the same five rows has one more finding. No card and no baseline line was added: the
  checker saw the new component by itself, because nine in ten listed scenes now carry it.
- The checker and its self-test (48 negative controls, at least one a rule) are in `/ship`'s gates.

## 2. The contract, in plain words

Each line is one column of the table. "The scene" is the scene the card's `SceneName` names.

| Column | What every card must have |
|---|---|
| panel | The card opens on a configure panel, and on the right one: the Maelstrom card on the Maelstrom panel, every `ArenaRules` card and every card on the arena panel's roster on the arena panel, every other card on the arcade panel. `ArenaRules` and the arena roster agree. |
| menu | Checked once, on the `(menu)` row, from `Menu_Main.unity` with the scene's overrides applied. Exactly one configure modal authors the launch panel list. The list has no empty slot, one panel of each class, and a panel class before its base class (the first panel that handles a card wins, so the arena panel must come before the arcade panel). Each panel has its name, briefing, Start button, waiting label, seat lineup, seat card and AI difficulty row wired; a different intensity button in each of its first four slots (slot n is intensity n+1) and none past slot four; three different domain tiles; a seat card with one wired team tile for Jade, Ruby and Gold; a difficulty row offering Easy, Medium, Hard and Legendary in that order; and at least as many lineup pedestals as its fullest card seats. A panel in its own window (arena, Maelstrom) names that window; the arcade panel, a child of the modal, names none. No scene override nulls a reference a panel wires in its prefab. |
| scene | The scene exists once and is enabled in the build settings. No other listed card launches the same scene. |
| card | A declared game mode nobody else on the rosters uses, a name, at least one hull, and ordered player, domain (1 to 3) and intensity (1 to 4) ranges. The seats the launch screen opens with fit the seats the card can hold. An arena card offers intensity 2 only. |
| ctrl | Exactly one `MiniGameControllerBase` subclass in the scene. The HUD, the scoreboard and the spawner each look up exactly one. |
| spawn | `ServerPlayerVesselInitializerWithAI` and `ClientPlayerVesselInitializer`, wired to each other, to the vessel prefab container, the AI player prefab and the AI profile list, with AI spawning on. |
| canvas | One instance of the shared `CORE/GameCanvas.prefab` (or a prefab variant of it, never a copy). Nothing removed from it in the scene, no override on it beyond root placement, and no second HUD, scoreboard or pause menu outside it. |
| hud, board, result, pause | The canvas carries the HUD, the scoreboard, the end-game sequencer and the pause menu, and the scene does not switch any of them off. |
| turns | One `TurnMonitorController` whose list names every turn monitor in the scene, with at least one. A monitor that is in the scene and not in the list never runs. A controller that ends the match only once its own objective is reached (a race: its `OnTurnEndedCustom` returns unless `IsObjectiveReached`) is named in `RealPlayRun.EndsOnlyOnItsObjective`, so the real-play run never ends it with a raised turn end, which would restart the race (24 cards today: 23 gate races and Skim Race). |
| score | The controller points at a `ScoringRuleSO`, or the scene has a score tracker. The card, the rule and the controller agree on whether lower is better. The rule is not another mode's (a cloned scene still scoring by its donor's rule). |
| platf | The scene has every platform component nine in ten listed scenes have: crystal manager, cell, the cell, flora and fauna network syncs, the volume HUD controller, the session-end listener. A component the controller's own family installs at spawn (`ElementalComebackSystem.EnsureExists`) counts as present. |
| wiring | No platform reference left empty that nine in ten scenes wire, and no reference to an object the scene no longer contains. |
| null | No scene override that nulls a reference a shared prefab wires. Overrides inside nested prefabs (the pause panel, the scoreboard rows) are resolved too. |
| events | No UnityEvent bound to a concrete controller subclass, and none that calls a method on nothing. |
| inten | The card's Min/MaxIntensity against the scene: an intensity-wise cell with fewer configs than the card offers, a `...ByIntensity` list shorter than the card offers, or a card that offers a range while nothing in the scene, the controller or its settings reads intensity. |
| doms | The card's Min/MaxDomainsAllowed against the scene: a domain controller, the one-team rule (a mode that ends only on a score against a rival is in `ArcadeGameConfigureModal.NeedsTwoTeams`, allows two domains and opens 2 seats / 2 domains), a fixed team shape placed in the scene, and a results screen wired to draw any number of teams plus the two-team versus layout. |
| seats | The card's seats (`SO_ArcadeGame.MaxSeats`) against where the scene can stand pilots: a start line from the controller, a ring round the cell, or at least as many spawn points as seats. With fewer points than seats two pilots spawn on the same point. |
| ai | The configure panel offers AI difficulty on every card, so the scene needs the spawner that stamps it on each AI seat, and a mode listed as carrying its own handicap (`AIDifficultyRules.HasOwnHandicap`) must be a gate race or the Skim Race. |
| hulls | Every hull the card lists has a prefab in the vessel prefab container, and that prefab carries an `AIPilot`. |

Checks that already existed are called, not copied: the roster, scene and build-settings index is
`check_gamelist_scenes.py`'s; the canvas override allow-list is `gamecanvas_unification_report.py`'s, now applied to
all 90 game scenes instead of the 15 it lists. `OneTeamStartRuleTests` holds the one-team rule in the Unity Test
Runner, which no CI runs; the `doms` column holds the same rule offline.

## 3. The per-game table

`ok` passes. `b` is an accepted exception. **`o`** is a known open defect. **`X`** would be a new finding (none today).
Regenerate with `python3 Tools/Build/check_arcade_contract.py --markdown`.

| Game | Scene | panel | menu | scene | card | ctrl | spawn | canvas | hud | board | result | pause | turns | score | platf | wiring | null | events | inten | doms | seats | ai | hulls |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| Skim Race | MinigameSkimRace | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **o** | ok | ok | ok | ok | ok | ok | ok | ok |
| Joust | MinigameJoust_Gameplay | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **o** | ok | ok | ok | ok | ok | ok | ok | ok |
| Scurry | MinigameScurryMultiplayer_Gameplay | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **o** | ok | ok | ok | ok | ok | ok | ok | ok |
| Maelstrom | Maelstrom | ok | - | ok | ok | b | b | b | b | b | b | b | b | b | b | ok | ok | ok | b | ok | ok | b | ok |
| Rampage | MinigameRampage | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Cleave | MinigameCleave | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Wildlife Liberation | MinigameWildlifeLiberation | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Dog Fight | MinigameDogFight | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| The Bends | MinigameBends | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Scarab Scramble | MinigameScarabScramble | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Salvo | MinigameSalvo | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Switchback | MinigameSwitchback | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Hijack | MinigameHijack | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Tollway | MinigameTollway | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Headlong | MinigameHeadlong | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Breakwater | MinigameBreakwater | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Skein | MinigameSkein | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Bloomrush | MinigameBloomrush | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Redline | MinigameRedline | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Wrecking Ball | MinigameWreckingBall | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Undertow | MinigameUndertow | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Waystation | MinigameWaystation | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Dustup | MinigameDustup | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Tapestry | MinigameTapestry | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Sirocco | MinigameSirocco | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Grizzly Charge | MinigameGrizzlyCharge | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Grizzly Time | MinigameGrizzlyTime | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Slingshot | MinigameSlingshot | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Warpline | MinigameWarpline | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Thresher Time | MinigameThresherTime | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Wrasse Run | MinigameWrasseRun | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Burrow Run | MinigameBurrowRun | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Scarab Rally | MinigameScarabRally | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Serpentine | MinigameSerpentTime | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Brittle Star Time | MinigameBrittleStarTime | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Hood | MinigameSerpentHood | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Lantern Run | MinigameLanternRun | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Thornline | MinigameThornline | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Decoy Run | MinigameDecoyRun | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Perch Run | MinigamePerchRun | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Slip Line | MinigameSlipLine | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Breach | MinigameBreach | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Jackstraw | MinigameJackstraw | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Flatline | MinigameFlatline | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Kelpwood | MinigameKelpwood | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Corona | MinigameCorona | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Harvest | MinigameHarvest | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Shatterplane | MinigameShatterplane | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Glasshouse | MinigameGlasshouse | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Chum | MinigameChum | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Starweave | MinigameStarweave | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Haul | MinigameHaul | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Hedgerow | MinigameHedgerow | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Longshot | MinigameLongshot | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Spearline | MinigameSpearline | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Riposte | MinigameRiposte | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Palisade | MinigamePalisade | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Larder | MinigameLarder | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Thornbush | MinigameThornbush | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Lancefall | MinigameLancefall | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Shockfront | MinigameShockfront | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Flitstrike | MinigameFlitstrike | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Honeycomb | MinigameHoneycomb | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Woodpecker | MinigameWoodpecker | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Stingherd | MinigameStingherd | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Trawl | MinigameTrawl | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Depth Charge | MinigameDepthCharge | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Ice Shelf | MinigameIceShelf | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Pod Hunt | MinigamePodHunt | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Railrush | MinigameRailrush | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Bullrush | MinigameBullrush | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Windrow | MinigameWindrow | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Landslide | MinigameLandslide | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Sentry | MinigameSentry | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Warren | MinigameWarren | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Cave-in | MinigameCaveIn | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Standoff | MinigameStandoff | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Cleaner Ram | MinigameCleanerRam | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Reefbuild | MinigameReefbuild | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Blastline | MinigameBlastline | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Snap | MinigameSnap | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Den Builder | MinigameDenBuilder | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Riptide | MinigameRiptide | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Marionette | MinigameMarionette | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Gorge | MinigameGorge | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Treeline | MinigameTreeline | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Undermine | MinigameUndermine | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Astro League | MinigameAstroLeague | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | **o** | ok | ok | ok | ok | ok | ok | ok | ok |
| Brood Rush | MinigameBroodRush | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Regatta | MinigameRegatta | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| Broadside | MinigameBroadside | ok | - | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok | ok |
| (every card) | (none) | - | - | - | - | - | - | - | - | - | - | - | - | **o** | - | - | - | - | - | - | - | - | - |
| (the configure panels) | (none) | - | ok | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |

## 4. What was fixed

| Card | File and field | Was | Now | Why |
|---|---|---|---|---|
| Joust | `Assets/_SO_Assets/Games/ArcadeGameJoust.asset`, `GolfScoring` | 0 | 1 | `JoustScoringRule.asset` has `golfRules: 1` and `JoustController.UseGolfRules` is true, so the scoreboard and the results screen sort lowest first. The card's flag is read by `LeaderboardsMenu`, which flips the sign of a lower-is-better score for display. The card was the only one of 90 that disagreed with its rule. |

Three first-pass findings were faults in the checker, not in the games, and were corrected in the checker:

- "A UnityEvent bound to `CosmicShore.SOAP.MiniGameDataSO`, a type that no longer exists" (90 scenes). The type was
  renamed to `CosmicShore.Utility.GameDataSO`, and the stale name is harmless: Unity resolves the method on the
  target object's own type whenever the target is set. The check was dropped.
- "No Cell in the scene" on four scenes whose cell lives in a prefab instance. The checker now reads components
  inside prefab instances with the scene's overrides applied.
- "No ElementalComebackSystem" on Joust and Scurry. `MultiplayerMiniGameControllerBase` creates it at spawn.

## 5. Open: what remains, with the exact place

Each is a line that starts with `OPEN` in `Tools/Build/arcade_contract_baseline.txt`. The gate prints them on every
run and does not fail on them. Delete the line when the finding is gone (a spent line fails the gate).

| # | Where | What | Why it was not fixed here |
|---|---|---|---|
| 1 | `Assets/_Scenes/Multiplayer Scenes/MinigameSkimRace.unity`, the `RacingCellVariant.prefab` instance | No `CellNetworkSync`, no `FloraNetworkSync` and no `FaunaPopulationSync` (new on `bleeding-edge` with pull request 2964) on the cell. 86 of 91 listed scenes have all three. `CellNetworkSync`'s own comment names Skim Race and Joust as scenes that should carry it: without it each peer computes the cell's phase and controlling domain for itself, and flora is not replicated. | It adds a `NetworkObject` and three network behaviours (two before `FaunaPopulationSync`) to a shipped multiplayer scene. That needs the editor (the in-scene `GlobalObjectIdHash`, a host and client play test). |
| 2 | `MinigameSkimRace.unity` | No `NetworkVolumeUIController`, so nothing drives the canvas's volume HUD. 89 of 91 scenes have one, including all 23 gate races. | A design answer: should a crystal race show the domain volume bar? |
| 3 | `Assets/_Scenes/Multiplayer Scenes/MinigameJoust_Gameplay.unity`, the `Cell.prefab` and `BigMembraneVariant.prefab` instances | No `CellNetworkSync`, no `FloraNetworkSync`, no `FaunaPopulationSync`. (The missing `NetworkCrystalManager` is by design: a joust is a collision, the mode has no crystals. It shares the baseline line because a line is one card and one rule.) | As 1. |
| 4 | `Assets/_Scenes/Multiplayer Scenes/MinigameScurryMultiplayer_Gameplay.unity`, the `Cell.prefab` and `BigMembraneVariant.prefab` instances | No `CellNetworkSync`, no `FloraNetworkSync`, no `FaunaPopulationSync`. | As 1. |
| 5 | `Assets/_Scenes/Multiplayer Scenes/MinigameAstroLeague.unity`, the scene's `Cell` | No `CellNetworkSync`, no `FloraNetworkSync`, no `FaunaPopulationSync`. | As 1. |
| 6 | `Assets/_Scripts/UI/UGSStatsManager.cs`, `LowerIsBetter` | The switch names Skim Race, Joust and Scurry. 66 listed cards score lower-is-better (card, rule and controller agree on each). For the other 63, any result that reaches `ReportModeResult` keeps the highest score as the mode's best. **Checked after the audit (parent session, 2026-12-13): none of the 63 reaches it.** The record's one writer is `ReportModeResult`, and only three listed scenes carry a component that calls it: `SkimRaceScoreTracker` (Skim Race), `JoustStatsReporter` (Joust) and `ScurryStatsReporter` (Scurry), the three modes the switch names. So no saved best is compared the wrong way today. What is true instead: the other 87 listed game scenes save no per-mode record at all (games played, games won, best score), and the switch becomes wrong the day one of the 63 gets a reporter. | The fix the code's own comment names (publish `SO_Game.GolfScoring` onto `GameDataSO`) changes how saved per-mode stats are compared, so it goes through whoever owns the stats funnel and the cloud data (`Docs/Analytics/DATA_ARCHITECTURE.md` section 10). |

Accepted, not open: the Maelstrom card (12 baseline lines, 18 findings; 17 before `FaunaPopulationSync`). Its scene is the tournament hub: it seats the
party, draws other cards and loads their scenes, so it has no mode controller, in-game canvas, turn monitors or arena.
Each mode it draws is checked on its own card.

Seen in passing, not part of this audit: `/ship`'s `card_short_lines` gate fails on `bleeding-edge` because
`ArcadeGameFulmen` is in `card_short_lines.json` and on no roster. A card that is on no roster is not checked here:
the contract covers what a player can launch.

### The menu side (added 2026-12-13, second pass)

The parent session asked for the menu half of the contract: that every listed card reaches a configure panel and that
the panel carries the controls. Result: **clean, nothing to fix and nothing baselined.** 86 cards open on the arcade
panel (`MinigameLaunchPanel`, `ConfigureView.prefab` nested in `ArcadeGameConfigureModal.prefab`), the 4 arena cards
on the arena panel (`ConfigureArenaView.prefab`) and the Maelstrom on its own (`ConfigureMaelstromView.prefab`). All
four cards on `ArenaGames.asset` have `ArenaRules` and no other listed card does. The two scene overrides that put the
arena and Maelstrom panels into slots 0 and 2 of the modal's list are present; losing either fails the gate now
(before, `SelectLaunchPanel` only logged a warning at runtime).

Three things worth knowing:

- **A checker fault found on the way.** Unity quotes a property path that ends in an index
  (`'launchPanels.Array.data[0]'`), and the first pass did not strip the quotes, so an override on a list element was
  not read. Fixed; no game scene gained a finding from it.
- **The three trailing empty slots in every panel's `intensityButtons`** (seven entries, four wired) are written on
  purpose by the generator (`Tools/Build/author_menu_configure.py`, `panel_body`: the four pips `+ [0, 0, 0]`). The
  code skips an empty slot everywhere it walks the list, so they do nothing. The generator does not say why it writes
  them; they are not a finding. A button wired past slot four would be one (it would be intensity 5 or more).
- **"Ascending order" is the list order itself.** A button holds no intensity of its own: the modal sets it from the
  slot (`level = i + 1`). So the rule is four different buttons in the first four slots, which is what was checked.
  Whether the four buttons sit left to right on screen in that order is not readable offline.

The only per-class knowledge the menu rules carry is how each of the three panel classes answers `Handles(card)` (three
lines, `PANEL_HANDLES`). A fourth panel class fails the gate until its line is added.

## 6. How to run it

```
python3 Tools/Build/check_arcade_contract.py              # the table, then findings; exit 1 on a new finding
python3 Tools/Build/check_arcade_contract.py --findings   # findings only
python3 Tools/Build/check_arcade_contract.py --json       # everything, with the facts read per card
python3 Tools/Build/check_arcade_contract.py --markdown   # the table in section 3
python3 Tools/Build/check_arcade_contract.py --no-baseline  # every finding, accepted or not
python3 Tools/Build/check_arcade_contract.py --self-test  # 48 negative controls: each rule is watched firing
bash .claude/skills/ship/gates.sh                          # runs it (and its self-test) with every other gate
```

A new card needs nothing: list it on `ArcadeGames.asset` or `ArenaGames.asset` and the next run checks it. A finding
on it is fixed at the source. If it is a real exception, add `<card> <rule> <reason>` to
`Tools/Build/arcade_contract_baseline.txt`. The `--json` output carries what was read for each card (controller,
monitors, how it scores, what reads intensity, where pilots stand, how its AI reads difficulty), which is also the
quickest way to see how a mode is built.

## 7. What a static read cannot tell (the limits)

- Whether the configure panel draws, a tile answers a tap or Start launches. The menu rules read wiring only.
- Whether a scene loads, a match starts, the scoreboard draws or the results screen appears. That is S3's runner.
- Whether the number the panel shows is the number the match runs at. That is S2's test matrix.
- "Reads intensity" means a list by intensity, an intensity-wise cell or the word in the controller's or its
  settings' code. It does not prove the four rungs play differently.
- The "nine in ten scenes" rules follow the fleet. If most scenes shared a mistake, the checker would call it normal.
- A reference set at runtime (Reflex injection, `FindFirstObjectByType`) is invisible; only serialized fields are read.

## 8. For S2 and S3

**For S2 (panel to launch data to spawn):**
- 78 cards author `MinDomainsAllowed: 2` and 26 modes are in `NeedsTwoTeams`. 14 cards open with 1 seat and need 2
  domains (the skill's "1 / 2 for a race against the arena"). The panel clamps domains to players
  (`ArcadeGameConfigureModal`, "DC <= PC"): worth a case that a 1-seat, 2-domain card shows and launches what it says.
- AI difficulty reaches the AI by three routes, and each wants a case: the pilot belief (67 cards), a gate race's
  own handicap applied at arm time (19 cards), and the five modes in `HasOwnHandicap` (Skim Race, Slingshot, Warpline,
  Regatta, Burrow Run).
- The four arena cards are pinned to intensity 2 and take their AI skill from the difficulty instead of the intensity
  (`ConfigureAIPilotForMode`).
- Seats: 3 cards stand pilots on authored spawn points (Skim Race 4, Joust 4, Astro League 4 points for 3 seats); the
  rest use the cell ring (64) or a start line (23).

**For S3 (play each game from the panel):**
- The five rows that are not clean are the ones to watch: Skim Race, Joust, Scurry and Astro League on a client peer
  (does the cell's colour and flora match the host's?), and the Maelstrom hub, which this checker cannot judge at all.
- Joust after the `GolfScoring` fix: the leaderboard's Joust scores should read positive and best-first.
- Every listed card's end screen order should match its controller's `UseGolfRules` (66 lowest first, 24 highest first).
