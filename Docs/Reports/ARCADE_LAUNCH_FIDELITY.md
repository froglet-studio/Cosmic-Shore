# Arcade launch fidelity: what the panel shows is what flies (report for Yash)

**From:** a Claude Code session for Yash, 2026-12-13. **Branch:** `claude/arcade-fidelity-s2-matrix`, not merged, no
pull request. **Status:** built and run on the no-Unity runner only. The fixes in the configure modal and the
spawner's refactor have **never run in the Unity editor or on a device**; the checks only Unity can make are in
`Docs/UNITY_VERIFICATION_CHECKLIST.md` ("Arcade launch fidelity").

Yash, 2026-12-13: "Whatever is there in the config panel should come in the game. I should not see after the game ends
that I chose one gold, one jade, one ruby, and here it shows I had a teammate of gold and one ruby. I chose no
intensity, it defaulted to 4, I saw it in the UI, but when I'm playing it's intensity 1 ... whenever we make another
100 arcade mini games, we should be able to get fast testing results, headless."

This is the fast layer of that ask: a test matrix that needs no Unity and runs in about a quarter of a second per game.
Two sibling pieces sit beside it: a static audit of every game scene (S1) and the Unity smoke runner playing each game
from the real panel (S3, `claude/arcade-fidelity-s3-realplay`).

## 1. In one minute

- **Every card on the Arcade list (87) and the Arena list (4) is opened on the real configure modal and the shipped
  panel prefabs, launched, and checked at four stages.** A card added to either list is covered the day it is listed,
  with no code.
- **17 setups a card by default** (touch nothing; four sequences that broke before; 12 seeded random ones): 1,547
  setups, 2,078 launches checked, 24 s for all 91 cards. The median card takes 0.25 s.
- **Three real mismatches were found and fixed**, each kept as a named test: a team the card cannot seat could be picked
  (Astro League), an AI could be shown in the hull its pilot then took (arena cards), and a guest who joined after the
  card opened was missing from the launch's seat count (every card). A fourth find was a panel left dead after the modal
  was switched off and on.
- **Two things about re-opening a card stay open** (section 6): they are about what a card remembers, not about a
  match differing from its panel.
- **Not covered:** a real scene load, the pixels of the real widgets, a second machine (section 7).

## 2. The chain

One launch is read at four stages, each as the same record (`ArcadeLaunchTerms`: `intensity`, `seatCount`,
`domainCount`, `humans[{clientId, domain, hull}]`, `ai[{ordinal, domain, level, hull}]`; the Unity smoke runner's JSON
uses the same field names), and the four must agree field by field.

| Stage | What it is | Where it is read |
|---|---|---|
| **SHOWN** | What the open panel draws | `ArcadeGameConfigureModal.ShownTerms()`: the lit button of the intensity row and the seats the lineup was last handed (each pilot's domain and hull, each AI's domain, level and hull). Read from what was drawn, never re-derived, so a panel that was not redrawn shows up as a difference. |
| **LAUNCHED** | What Start leaves in `GameDataSO` | `ArcadeLaunchTerms.Launched`: `SelectedIntensity`, `SelectedPlayerCount`, `RequestedDomainCount`, `RequestedAIDomains` / `Difficulties` / `Vessels`, `LaunchDomains`, each pilot's own hull. Written by the real `SyncAllGameDataForLaunch`, reached by pressing the panel's Start button. |
| **SEATED** | What the match's spawn seats from that | `ArcadeLaunchTerms.Seated`, which runs the spawner's own statics in the spawner's order: `SeatHumansForMatch`, `PlacedOrBalancedDomain`, `SeatAIHull`, `RequestedAIDifficultyAt`. Also: the count the match is sized from equals the pilots seated. |
| **REPORTED** | The team each pilot's scoreboard row is drawn under | The seated pilots through `ScoreResultBuilder` and `ScoreboardLadder.Build`. |

**It drives the real code.** The rig (`ArcadeLaunchRig`) starts a Netcode host on the runner's engine, spawns one
`Player` per human, spawns the real `ArcadeConfigSyncManager`, adds the real `ArcadeGameConfigureModal` and instantiates
the three shipped panel prefabs (`ConfigureView`, `ConfigureArenaView`, `ConfigureMaelstromView`) on the shipped
`Runtime GameData` and `ArcadeGameConfig` assets. A test presses what a player presses: the intensity buttons, the
domain tiles and their + AI, the lineup's Add AI and ✕, a pedestal and the seat card's team tiles, the AI difficulty
row, the arena's vessel arrows and SELECT VESSEL, Ready and Start. Between launches it does what the menu scene does on
load (the runtime reset, the menu's own seed of intensity and hull, every pilot back on Jade, a new sync manager).

To make the spawn testable, three of the spawner's decisions were moved, unchanged, into statics that both the spawner
and the test call (`ServerPlayerVesselInitializerWithAI.SeatHumansForMatch`, `PrepareAISeating`, `SeatAIHull`).

## 3. The one command

```
DOTNET10_ROOT=$HOME/.dotnet10 bash Tools/Build/prisma_edit_mode_tests/run.sh \
  Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityMatrixTests.cs Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs
```

The first run builds the engine and the game's scripts (several minutes); after that the whole matrix is about 25 s of
tests. It needs the .NET 10 SDK (the runner's header says how to install it). One NUnit case per card, named after the
card, so the result table says which game failed.

| To | Set |
|---|---|
| run one game (a new one, say) | `ARCADE_FIDELITY_CARD=Slingshot` (part of the card asset's name) |
| run more random setups a card | `ARCADE_FIDELITY_SETUPS=150` (default 12, the constant `RandomSetupsPerCard`) |
| use another base seed | `ARCADE_FIDELITY_SEED=7` (default 20261213, the constant `BaseSeed`) |
| also check what a re-opened card shows | `ARCADE_FIDELITY_REOPEN=1` (fails today, section 6) |
| write the run's coverage counts to a file | `ARCADE_FIDELITY_SUMMARY=/path/file.txt` |

A failure reads `card [setup, seed N] STAGE -> STAGE field: expected -> actual`, followed by both stages in full.
The same card, setup count and seed reproduce it exactly: every setup starts from a fresh install's remembered values.

The suite is also listed in `Tools/Build/prisma_edit_mode_tests/suites.txt`. **That default list does not build on
`bleeding-edge` today**, for reasons outside this work (`OfflineSessionTests.cs` uses `[UnityTest]`,
`UgsRequestPolicyTests.cs` uses `LobbyExceptionReason`; neither is in the runner's engine), so use the command above
until those two are fixed or taken off the list.

In the Editor's Test Runner the suite reports itself Ignored: it needs Netcode in Play mode, which edit mode does not
have.

## 4. What a card is put through

| Setup | What it does |
|---|---|
| default | Open the card, touch nothing, Start (an arena card: SELECT VESSEL on the hull shown, then Start). |
| seat count after placing AI | + AI on Gold, Add AI, ✕ the first AI, + AI on Ruby, Start. |
| domain after the bots were drawn | Open (the card draws its default bots), tap Ruby, tap Gold, Start. |
| card A then card B | Open the next card on the list, set its intensity, domain, an AI and Hard, close it; open this card, Start. |
| launch, menu, launch untouched | Set intensity to the card's highest, Ruby, + AI on Gold, Hard; Start; back through the menu (which re-seeds intensity to 1); the card re-opens on its remembered values (checked equal to the launch) and is started untouched. |
| random 0 .. N-1 | A seeded party of 1 to 3 humans; one time in four another card is opened and pressed first; then one or two launches, each after 0 to 7 random presses (intensity, own domain by tile or seat card, + AI on a tile, Add AI, ✕, move an AI, every AI's level, one AI's level, a guest's domain, the arena's vessel arrows for the pilot or the picked AI, a guest joining, a guest leaving) or, for a second launch, untouched. |

A Start that the panel rightly holds (a mode that needs two teams, with everyone on one) is counted and checked to have
written nothing.

**The default run** (seed 20261213, 12 random setups a card), by the official command:

| | |
|---|---|
| cards | 91 (87 Arcade, 4 Arena) |
| setups | 1,547 |
| launches checked through all four stages | 2,078 |
| Starts held by the one-team rule | 125 |
| launches with AI / with 3 or more AI | 1,508 / 184 |
| launches with guests | 623 |
| launches off the menu's intensity | 531 |
| launches with the host off Jade | 700 |
| launches with an AI on a human's team | 196 |
| launches with AI on different levels | 58 |
| runtime, all 91 card cases | 23.2 s (median card 0.25 s, slowest 0.48 s: Scurry) |
| the 14 named tests and controls | under 0.3 s together |
| result | 105 of 105 cases pass |

**The wide sweeps** (150 random setups a card): run twice on the final code, both clean.

| Seed | Setups | Launches checked | Starts held | With guests | With AI | Runtime | Result |
|---|---|---|---|---|---|---|---|
| 20261213 | 14,105 | 19,571 | 1,500 | 7,508 | 12,884 | 3.7 min | 105 of 105 pass |
| 7 | 14,105 | 19,609 | 1,451 | 7,649 | 12,904 | 3.8 min | 105 of 105 pass |

## 5. Mismatches found, and fixed

Each was found by the matrix, has its root cause fixed in game code, and is kept as a named test that fails when the
fix is taken out (checked: all three fail with the fixes disabled).

| # | Card, setup, seed | Field | What the player saw | Root cause | Fix |
|---|---|---|---|---|---|
| 1 | Astro League, "domain after the bots were drawn" (no seed: a named setup) | `humans[0].domain` Gold -> Jade | Tapped Gold; the tile lit and the chip moved; the match seated them on Jade and the console said "pressed Start on Gold and was moved to Jade". | Astro League seats two teams (`MaxDomainsAllowed` 2). The domain tiles offered all three on every card; the spawn widens the match for a pick only up to the mode's limit and re-seats a pilot beyond it. + AI on Gold placed a bot on a team the mode never scores. | A team the card cannot seat is not offered: its tile is hidden, and a pick, an Add AI or a moved AI on it is refused (`CardSeatsTeam`, `ArcadeGameConfigureModal.SeatLineup.cs`). Test: `AstroLeague_ATeamTheCardCannotSeat_IsNotOffered`. |
| 2 | Broadside, random 26, seed 1930511517 (also Regatta 711296495 and Astro League -1704776935; found in a 150-setup sweep, and the random presses have grown since, so the named test is the record) | `ai[0].hull` Scarab -> Stoat | Put an AI in a hull, then took that hull themselves with SELECT VESSEL; the panel showed both in it; the AI flew another hull. | An AI's hull pick was checked only against the claims standing when it was made. The spawn seats the humans' hulls first and deals an AI whose pick is "already flown" another. | On an arena card a pilot's claim releases any AI's pick of that hull, and its pedestal shows no hull decided, which is what the spawn then deals (`ReleaseAiHullsPilotsClaimed`, `ArcadeGameConfigureModal.ShownIsFlown.cs`). Test: `Broadside_AnAiPutInTheHullThePilotThenClaims_ShowsNoHullOfItsOwn`. |
| 3 | Skim Race, random 1, seed 2098106058 (60 of the 1,547 default setups, on 35 cards) | `seatCount` 2 -> 1 | A friend joined the party while the card was open; the lineup showed both pilots; the match was sized for one. | The seat count was only raised by the controls. A guest arriving redrew the lineup but left the count at what the card opened with, and the launch wrote that count: the spawn ring and the crystal count read it. | When the party outgrows the seat count, the count follows it through its one writer (`SeatCountFollowedTheParty`, same file). Test: `SkimRace_AGuestWhoJoinsAfterTheCardOpened_IsCountedInTheLaunch`. |
| 4 | every card, after the modal was disabled and enabled | (no launch) | Not seen by a player as far as is known. The intensity row, tiles and Start of the next card did nothing. | `OnDisable` unwires the active panel and keeps it; the next card on the same panel was "not a change" and was never wired again. | `SelectLaunchPanel` wires the panel whenever it is not wired. Whether the shipped menu can reach this is for Unity to say (checklist). |

The earlier bugs this work started from are held too, each with a control that breaks the chain the way the bug did:
intensity shown 4 and flown 1 (`Control_TheMenusIntensityLandingAfterStart_IsCaught`), a pilot shown on Ruby and flown
elsewhere (`Control_APilotMovedAfterStart_IsCaught`), an AI shown on Gold and flown on Jade
(`Control_AnAiSeatedOffItsShownDomain_IsCaught`), a scoreboard row under another team
(`Control_AScoreboardRowUnderAnotherTeam_IsCaught`). Further controls cover a stale intensity row, an AI's level, the
seat and domain counts, a pilot's hull, an AI's hull, and every field of the comparison.

## 6. Open

1. **A remembered pilot domain can come back as Jade.** Seen with `ARCADE_FIDELITY_REOPEN=1` in 131 of 4,095 setups,
   for example Skim Race seed 2098106073: launched solo on Gold, re-opened on Jade. Cause: `RestoreRememberedDomain`
   resolves the remembered domain against the remembered domain COUNT (`LaunchPreferenceRules.ResolvePilotDomain`), and
   a solo launch's count is 1 even though the pilot flew Gold (the spawn widens the match for a pick). The match still
   flies what the re-opened panel shows, so this is not a panel-versus-match mismatch; it is a card not remembering a
   pick. The rule is written down as intended ("falls back to Jade"), so it was not changed. Proposed: resolve against
   the teams the card seats (`CardSeatsTeam`) instead.
2. **A remembered roster of more than three seats can lose its last bots on a card that opens on one domain.** Same
   switch, 4 of 4,095 setups: Burrow Run seed -1504179530 (4 seats launched, 3 re-opened), Chum -19554380, Longshot
   1291443321, Den Builder 379611923. This is the bug the sibling branch `claude/arcade-fidelity-s3-realplay` found and
   fixed in `RestoreRememberedRoster` (the restored bots declare their domains before the seats are counted). It is not
   fixed here, to keep the two branches from editing the same lines.
3. **Merging with S3:** both branches touch `ArcadeGameConfigureModal.cs` in different places (no textual conflict
   expected). That file is at its size limit (`check_agent_first.py`: baseline 3,535 plus 40); this branch adds 1 line
   and S3 adds 8, so the merge will need S3's comment trimmed or moved to a partial file. After the merge the rig can
   use S3's public accessors (`OpenCard`, `ActiveLaunchPanel`) in place of two private-field reads.
4. **The runner's default suite list is broken on the trunk** (section 3).
5. **`check_agent_first.py` and `ship/gates.sh` fail on the trunk for files this branch does not touch.**
   `check_agent_first.py`: five files over their size baseline and one reflection count. `gates.sh`: `doc_summaries`
   (`StoatSlingExecutor.cs`), `card_short_lines` (Fulmen), `colour_trace` (`SwarmFauna.cs`), `colour_grade` (stale
   json) and a pilot portrait that drifted from its source. Its two reference compiles (player and editor) pass with
   this branch's files, and nothing of this branch is in either list.

## 7. Not covered

- **A real scene load and a real spawn.** No game scene is loaded and no vessel is spawned. SEATED is the spawner's
  decisions, not its Netcode calls, and it seats an unpicked AI hull with the first free hull of the card where a match
  draws at random (the test only holds such a hull to the card's list). A scene's own AI templates
  (`aiInitializeDatas`) are not read. This is S3's ground.
- **The Maelstrom after the hub.** Its card is launched and checked like the others, but its bots are dealt by the hub
  (`MaelstromController.ApplyRoster`), which is not run.
- **The pixels.** SHOWN is the data the widgets were handed (the lit button, the lineup's seats), not a rendered
  frame: a pedestal that draws the wrong sprite for a right seat would pass. The domain tiles' avatar chips are spawned
  but not read.
- **A second machine.** Guests are Players on the host; what a guest's own panel shows, and the replication to it, is
  not run. A guest's Ready, hull commit and domain pick are made the way their machine would make them.
- **The real scoreboard and end screen scenes.** REPORTED uses the shared builders every scoreboard draws from; each
  game's own scoreboard wiring is S1's audit.
- **Weekly challenge, quest-pinned and squad launches, the Deal / Draft / Squad vessel modes, crew seats, a spectator.**
  The matrix opens every card the ordinary way, in Pick mode.
- **Each mode's own use of intensity.** The chain ends at the value the scene reads (`SelectedIntensity`); what a mode
  builds from it is not checked.
- **Unity itself.** Everything here ran on the no-Unity engine.

## 8. Files

| | |
|---|---|
| `Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityMatrixTests.cs` | The matrix, the named regressions and the negative controls. |
| `Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs` | The rig: host, players, sync manager, modal, panels; what a player presses; the stages. |
| `Assets/_Scripts/Controller/Multiplayer/ArcadeLaunchTerms.cs` | The record, `Launched`, `Seated`, `FirstDifference`. |
| `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.ShownTerms.cs` | What the panel shows now, as that record. |
| `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.ShownIsFlown.cs` | Fixes 2 and 3. Fix 1 is `CardSeatsTeam` in `...SeatLineup.cs`. |
| `Assets/_Scripts/Controller/Multiplayer/ServerPlayerVesselInitializerWithAI.cs` | The seating statics the test shares with the spawn. |

## 9. Runtime per card (default run: 17 setups a card)

| Card | List | Setups | Launches checked | Starts held | ms |
|---|---|---|---|---|---|
| SkimRace | Arcade | 17 | 23 | 0 | 297 |
| Joust | Arcade | 17 | 19 | 4 | 233 |
| Salvo | Arcade | 17 | 25 | 0 | 239 |
| Switchback | Arcade | 17 | 25 | 0 | 271 |
| Hijack | Arcade | 17 | 23 | 0 | 220 |
| Tollway | Arcade | 17 | 24 | 0 | 285 |
| Headlong | Arcade | 17 | 26 | 0 | 267 |
| Breakwater | Arcade | 17 | 22 | 0 | 217 |
| Skein | Arcade | 17 | 24 | 0 | 308 |
| Bloomrush | Arcade | 17 | 23 | 0 | 257 |
| Redline | Arcade | 17 | 22 | 0 | 274 |
| WreckingBall | Arcade | 17 | 21 | 0 | 216 |
| Scurry | Arcade | 17 | 26 | 0 | 476 |
| Undertow | Arcade | 17 | 18 | 7 | 272 |
| Waystation | Arcade | 17 | 25 | 0 | 271 |
| Dustup | Arcade | 17 | 16 | 9 | 204 |
| Tapestry | Arcade | 17 | 25 | 0 | 254 |
| Sirocco | Arcade | 17 | 25 | 0 | 282 |
| GrizzlyCharge | Arcade | 17 | 19 | 6 | 306 |
| GrizzlyTime | Arcade | 17 | 24 | 0 | 282 |
| Slingshot | Arcade | 17 | 27 | 0 | 266 |
| Warpline | Arcade | 17 | 25 | 0 | 247 |
| ThresherTime | Arcade | 17 | 21 | 0 | 254 |
| Maelstrom | Arcade | 17 | 18 | 6 | 251 |
| WrasseRun | Arcade | 17 | 26 | 0 | 272 |
| BurrowRun | Arcade | 17 | 21 | 0 | 169 |
| ScarabRally | Arcade | 17 | 24 | 0 | 224 |
| SerpentTime | Arcade | 17 | 25 | 0 | 205 |
| BrittleStarTime | Arcade | 17 | 26 | 0 | 229 |
| SerpentHood | Arcade | 17 | 13 | 10 | 193 |
| LanternRun | Arcade | 17 | 23 | 0 | 201 |
| Thornline | Arcade | 17 | 25 | 0 | 249 |
| DecoyRun | Arcade | 17 | 24 | 0 | 241 |
| PerchRun | Arcade | 17 | 25 | 0 | 238 |
| Rampage | Arcade | 17 | 27 | 0 | 328 |
| SlipLine | Arcade | 17 | 24 | 0 | 279 |
| Breach | Arcade | 17 | 27 | 0 | 273 |
| Jackstraw | Arcade | 17 | 18 | 6 | 221 |
| Flatline | Arcade | 17 | 20 | 1 | 186 |
| Kelpwood | Arcade | 17 | 19 | 4 | 256 |
| Corona | Arcade | 17 | 23 | 4 | 267 |
| Harvest | Arcade | 17 | 27 | 0 | 260 |
| Shatterplane | Arcade | 17 | 22 | 0 | 214 |
| Glasshouse | Arcade | 17 | 25 | 0 | 219 |
| Chum | Arcade | 17 | 25 | 0 | 197 |
| Cleave | Arcade | 17 | 25 | 0 | 371 |
| Starweave | Arcade | 17 | 22 | 0 | 266 |
| Haul | Arcade | 17 | 23 | 0 | 271 |
| Hedgerow | Arcade | 17 | 22 | 0 | 247 |
| Longshot | Arcade | 17 | 25 | 0 | 244 |
| Spearline | Arcade | 17 | 24 | 0 | 301 |
| Riposte | Arcade | 17 | 20 | 2 | 292 |
| Palisade | Arcade | 17 | 25 | 0 | 323 |
| Larder | Arcade | 17 | 21 | 5 | 254 |
| Thornbush | Arcade | 17 | 25 | 0 | 245 |
| Lancefall | Arcade | 17 | 24 | 0 | 280 |
| WildlifeLiberation | Arcade | 17 | 24 | 0 | 221 |
| Shockfront | Arcade | 17 | 19 | 5 | 300 |
| Flitstrike | Arcade | 17 | 18 | 7 | 309 |
| Honeycomb | Arcade | 17 | 22 | 0 | 286 |
| Woodpecker | Arcade | 17 | 25 | 0 | 238 |
| Stingherd | Arcade | 17 | 20 | 1 | 223 |
| Trawl | Arcade | 17 | 23 | 0 | 267 |
| DepthCharge | Arcade | 17 | 23 | 0 | 228 |
| IceShelf | Arcade | 17 | 24 | 0 | 209 |
| PodHunt | Arcade | 17 | 19 | 4 | 240 |
| Railrush | Arcade | 17 | 16 | 7 | 219 |
| DogFight | Arcade | 17 | 18 | 6 | 282 |
| Bullrush | Arcade | 17 | 23 | 2 | 216 |
| Windrow | Arcade | 17 | 25 | 0 | 214 |
| Landslide | Arcade | 17 | 26 | 0 | 262 |
| Sentry | Arcade | 17 | 24 | 1 | 314 |
| Warren | Arcade | 17 | 24 | 0 | 217 |
| CaveIn | Arcade | 17 | 24 | 0 | 204 |
| Standoff | Arcade | 17 | 16 | 7 | 230 |
| CleanerRam | Arcade | 17 | 18 | 8 | 275 |
| Reefbuild | Arcade | 17 | 26 | 0 | 275 |
| Blastline | Arcade | 17 | 23 | 0 | 216 |
| Bends | Arcade | 17 | 19 | 5 | 268 |
| Snap | Arcade | 17 | 23 | 3 | 324 |
| DenBuilder | Arcade | 17 | 23 | 0 | 199 |
| Riptide | Arcade | 17 | 25 | 0 | 208 |
| Marionette | Arcade | 17 | 22 | 2 | 222 |
| Gorge | Arcade | 17 | 25 | 0 | 218 |
| Treeline | Arcade | 17 | 25 | 0 | 256 |
| Undermine | Arcade | 17 | 26 | 0 | 262 |
| ScarabScramble | Arcade | 17 | 26 | 0 | 242 |
| AstroLeague | Arena | 17 | 23 | 0 | 214 |
| BroodRush | Arena | 17 | 24 | 0 | 257 |
| Regatta | Arena | 17 | 25 | 0 | 297 |
| Broadside | Arena | 17 | 21 | 3 | 331 |
