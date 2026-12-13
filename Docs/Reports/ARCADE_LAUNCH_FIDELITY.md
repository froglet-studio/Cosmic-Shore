# Arcade launch fidelity: what the panel shows is what flies (report for Yash)

**From:** a Claude Code session for Yash, 2026-12-13 (two rounds; the second added Play Again, the other launch routes
and fixes 5 to 9). **Branch:** `claude/arcade-fidelity-s2-matrix`, not merged, no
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
  panel prefabs, launched, and checked at four stages, then seated twice more as Play Again.** A card added to either
  list is covered the day it is listed, with no code.
- **18 setups a card by default** (touch nothing; five sequences that broke before; 12 seeded random ones): 1,638
  setups, 24 s for all 91 cards. The median card takes 0.25 s.
- **The other ways into a match are driven too** (second round, section 4b): the weekly challenge on every card, a
  squad taken in, the arena's Pick / Random / Draft / Squad hulls with one to three humans, the Maelstrom's rounds,
  and the end screen's breath button (next rung and crossing) from every arcade card. About 5 s more.
- **Ten real mismatches were found and fixed**, each kept as a named test (section 5). A further find was a panel
  left dead after the modal was switched off and on.
- **Two things stay open** (section 6): the remembered roster that loses a bot (fixed on S3's branch, not here) and a
  crossing by humans alone on one team.
- **Not covered:** a real scene load, the pixels of the real widgets, a second machine (section 7).

## 2. The chain

One launch is read at four stages, each as the same record (`ArcadeLaunchTerms`: `intensity`, `seatCount`,
`domainCount`, `humans[{clientId, domain, hull}]`, `ai[{ordinal, domain, level, hull}]`; the Unity smoke runner's JSON
uses the same field names), and the four must agree field by field.

| Stage | What it is | Where it is read |
|---|---|---|
| **SHOWN** | What the open panel draws | `ArcadeGameConfigureModal.ShownTerms()`: the lit button of the intensity row and the seats the lineup was last handed (each pilot's domain and hull, each AI's domain, level and hull). Read from what was drawn, never re-derived, so a panel that was not redrawn shows up as a difference. |
| **LAUNCHED** | What Start leaves in `GameDataSO` | `ArcadeLaunchTerms.Launched`: `SelectedIntensity`, `SelectedPlayerCount`, `RequestedDomainCount`, `RequestedAIDomains` / `Difficulties` / `Vessels`, `LaunchDomains`, each pilot's own hull. Written by the real `SyncAllGameDataForLaunch`, reached by pressing the panel's Start button. |
| **SEATED** | What the match's spawn seats from that | `ArcadeLaunchTerms.Seated`, which runs the spawner's own statics in the spawner's order: `SeatHumansForMatch`, `PlacedOrBalancedDomain` (or `DealtDomain` in a Maelstrom round), `SeatAIHull`, `RequestedAIDifficultyAt`, then each pilot's own `Player.PrepareForNewScene` (the owner's hull is re-read from the shared selection there). Also: the count the match is sized from equals the pilots seated. |
| **REPORTED** | The team each pilot's scoreboard row is drawn under | The seated pilots through `ScoreResultBuilder` and `ScoreboardLadder.Build`. |
| **PLAY AGAIN** (x2) | The rematch | What the host's controller does when the mode reloads its scene (`ExecuteSceneReloadReplay`: the runtime reset, the same scene, nothing of the launch written again), then SEATED once more; held equal to the first seating in both directions. The in-place replay path keeps the same pilots and seats nobody, so there is nothing to compare there. |

**It drives the real code.** The rig (`ArcadeLaunchRig`) starts a Netcode host on the runner's engine, spawns one
`Player` per human, spawns the real `ArcadeConfigSyncManager`, adds the real `ArcadeGameConfigureModal` and instantiates
the three shipped panel prefabs (`ConfigureView`, `ConfigureArenaView`, `ConfigureMaelstromView`) on the shipped
`Runtime GameData` and `ArcadeGameConfig` assets. A test presses what a player presses: the intensity buttons, the
domain tiles and their + AI, the lineup's Add AI and ✕, a pedestal and the seat card's team tiles, the AI difficulty
row, the arena's vessel arrows and SELECT VESSEL, Ready and Start. Between launches it does what the menu scene does on
load (the runtime reset, the menu's own seed of intensity and hull, every pilot back on Jade, a new sync manager).

To make the spawn testable, three of the spawner's decisions were moved, unchanged, into statics that both the spawner
and the test call (`ServerPlayerVesselInitializerWithAI.SeatHumansForMatch`, `PrepareAISeating`, `SeatAIHull`,
`DealtDomain`).

## 3. The one command

```
DOTNET10_ROOT=$HOME/.dotnet10 bash Tools/Build/prisma_edit_mode_tests/run.sh \
  Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityMatrixTests.cs \
  Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityRoutesTests.cs Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs
```

The first run builds the engine and the game's scripts (several minutes); after that the whole suite is about 30 s of
tests. It needs the .NET 10 SDK (the runner's header says how to install it). One NUnit case per card, named after the
card, so the result table says which game failed.

| To | Set |
|---|---|
| run one game (a new one, say) | `ARCADE_FIDELITY_CARD=Slingshot` (part of the card asset's name) |
| run more random setups a card | `ARCADE_FIDELITY_SETUPS=150` (default 12, the constant `RandomSetupsPerCard`) |
| use another base seed | `ARCADE_FIDELITY_SEED=7` (default 20261213, the constant `BaseSeed`) |
| also check what a re-opened card shows | `ARCADE_FIDELITY_REOPEN=1` (fails today only on the remembered-roster cases, section 6) |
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
| the menu's seed lands before Start | Set the card's highest intensity, step the hull (arena), add an AI, claim the hull (arena); then the menu's own seed of the shared fields lands (intensity 1, the menu's hull, a seat count of 1, the arena flags), as it does on its own schedule; Start. Added after a mutation showed the matrix blind here (section 4c). |
| launch, menu, launch untouched | Set intensity to the card's highest, Ruby, + AI on Gold, Hard; Start; back through the menu (which re-seeds intensity to 1); the card re-opens on its remembered values (checked equal to the launch) and is started untouched. |
| random 0 .. N-1 | A seeded unlock ceiling for the card (everything, or a new player's level 3; a second launch may find it lowered); a seeded party of 1 to 3 humans; one time in four another card is opened and pressed first; then one or two launches, each after 0 to 7 random presses (intensity, own domain by tile or seat card, + AI on a tile, Add AI, ✕, move an AI, every AI's level, one AI's level, a guest's domain, the arena's vessel arrows for the pilot or the picked AI, a guest joining, a guest leaving, the Vessels row's mode, the menu's seed landing) or, for a second launch, untouched. |

A Start that the panel rightly holds (a mode that needs two teams, with everyone on one) is counted and checked to have
written nothing.

**The default run** (seed 20261213, 12 random setups a card), by the official command:

| | |
|---|---|
| cards | 91 (87 Arcade, 4 Arena) |
| setups | 1,638 |
| launches checked through all four stages and two rematches | 2,122 |
| Starts held by the one-team rule | 135 |
| runtime, all 91 card cases | 26.7 s (median card 0.29 s, slowest 0.47 s) |
| the route tests (4b) | 4.7 s together |
| the named tests and controls | under 0.5 s together |
| result | 117 of 117 cases pass |

**The wide sweep** on the third round's code (150 random setups a card, seed 20261213, re-open check on): 14,196
setups, 19,992 launches, 4.5 min. No launch differed from its panel, its seating, its scoreboard or its rematches. The
re-open check failed on 6 remembered rosters (section 6, item 1) and on 38 cases that were the check's own expectation
(a remembered level 4 rightly re-opens on 3 once less is unlocked); with that expectation corrected, a 60-setup re-open
run (6,006 setups) fails only on 2 remembered rosters. Earlier sweeps: seed 7, second round's code, 14,105 setups,
only 21 remembered rosters.

## 4c. The mutation that showed a hole, and the intensity locks

**The menu's seed.** The parent session deleted one line of game code, the launch-time `SyncGameDataIntensity()` in
`ArcadeGameConfigureModal.SyncLaunchTermsFromRow` (the fix for "re-opened on Intensity 4, launched at 1"), and the first
matrix stayed green: no setup had the menu write the shared fields while a card was open. With the setup above and the
same mutation:

| | Result |
|---|---|
| line deleted | 94 of 115 cases FAIL; 118 mismatch lines, all `SHOWN -> LAUNCHED intensity: N -> 1` (4 -> 1 ninety-five times, 2 -> 1 sixteen, 3 -> 1 seven) |
| line restored | all pass |

The controls now fail by their own assertion when a break is not reported (`Caught`), never by an exception.
The same setup found mismatch 10 (the hull).

**What the player has unlocked.** The rig now stands the game's own `GameModeProgressionService` on the shipped
`ProgressionConfig` (a new player has levels 1 to 3 of a mode: `DefaultMaxIntensity` is 3, not 2), with the developer
unlock off, and sets a mode's ceiling through the service's own setters. Held at every launch
(`IntensityLockMismatch`): the lit button is the level the card holds, which is the level Start writes; a locked level
is never lit and never launched; an arena card holds the arena intensity and a weekly challenge its pinned level,
whatever is unlocked (the weekly test runs every other card at a new player's ceiling). A press on a locked level must
move nothing; a press on an unlocked one must be held. Named test `IntensityLocks_ALockedLevelIsNeverLitOrLaunched`:
a remembered 4 comes back as 3 for a player with 3 unlocked, the locked 4 refuses the press, and its controls (a
button lit without the card written; a locked level written to the card) are caught. The matrix found no mismatch on
this axis beyond rule 11 below.

## 4b. The other ways into a match

| Route | How it is driven | What is held |
|---|---|---|
| Weekly challenge, all 91 cards | `OpenForWeeklyChallenge` with a challenge at the card's highest intensity on Ruby. | The panel shows the challenge's intensity (an arena card its arena intensity), its domain, the card's opening seat count; no press moves any of them; then the whole chain, and the default AI level. Control: a pinned intensity changed behind the panel. |
| A squad taken in | `SquadLaunchIntent.Set` (what Take into does), then the card. Skim Race, Slingshot, Regatta, Astro League. | The pilot is shown and flown on the squad's domain; Jade on a card that does not seat it. Control: no squad, Jade. |
| Arena hulls: Pick, Random, Draft, Squad | Every arena card x 4 modes x 1 to 3 humans (Astro League's seats allowing), one AI added; the Vessels row stepped to the mode; frames and the server clock run until the selection ends (a draft seat nobody picks for is picked for by the host when its turn runs out); a guest's machine asks for its deal. | Start is let go; every pilot and AI flies the hull its seat shows; one pilot a hull. |
| The Maelstrom | The Maelstrom card launched from its panel (12 seeded setups, one or two humans), then the real `MaelstromController`: `StartMaelstrom`, and for three rounds `PrepareNextRound`, `ApplyRoster`, `BeginNextRound` (its launch of the dealt game), the round's results recorded through `OnMiniGameEnd`. | Each round is the dealt game at the intensity the hub names, within the panel's ceiling and the game's own range; it seats the panel's field: every pilot's domain, every AI's domain and level, the same in rounds two and three; inside what the dealt game can seat. Control: a dealt seat moved. |
| The end screen's breath button | From a match on every arcade card (3 setups each), `ScoreboardBreath.Launch` for the next rung and for a crossing to Regatta, Broadside or Brood Rush in turn. | Next rung: the same card, one intensity up, exactly the roster just played. Crossing: the named card at the arena intensity, the same pilots, domains and AI levels, inside what that card can seat. Controls: another roster, another intensity. |

## 5. Mismatches found, and fixed

Each was found by the matrix, has its root cause fixed in game code, and is kept as a named test that fails when the
fix is taken out (checked: all three fail with the fixes disabled).

| # | Card, setup, seed | Field | What the player saw | Root cause | Fix |
|---|---|---|---|---|---|
| 1 | Astro League, "domain after the bots were drawn" (no seed: a named setup) | `humans[0].domain` Gold -> Jade | Tapped Gold; the tile lit and the chip moved; the match seated them on Jade and the console said "pressed Start on Gold and was moved to Jade". | Astro League seats two teams (`MaxDomainsAllowed` 2). The domain tiles offered all three on every card; the spawn widens the match for a pick only up to the mode's limit and re-seats a pilot beyond it. + AI on Gold placed a bot on a team the mode never scores. | A team the card cannot seat is not offered: its tile is hidden, and a pick, an Add AI or a moved AI on it is refused (`CardSeatsTeam`, `ArcadeGameConfigureModal.SeatLineup.cs`). Test: `AstroLeague_ATeamTheCardCannotSeat_IsNotOffered`. |
| 2 | Broadside, random 26, seed 1930511517 (also Regatta 711296495 and Astro League -1704776935; found in a 150-setup sweep, and the random presses have grown since, so the named test is the record) | `ai[0].hull` Scarab -> Stoat | Put an AI in a hull, then took that hull themselves with SELECT VESSEL; the panel showed both in it; the AI flew another hull. | An AI's hull pick was checked only against the claims standing when it was made. The spawn seats the humans' hulls first and deals an AI whose pick is "already flown" another. | On an arena card a pilot's claim releases any AI's pick of that hull, and its pedestal shows no hull decided, which is what the spawn then deals (`ReleaseAiHullsPilotsClaimed`, `ArcadeGameConfigureModal.ShownIsFlown.cs`). Test: `Broadside_AnAiPutInTheHullThePilotThenClaims_ShowsNoHullOfItsOwn`. |
| 3 | Skim Race, random 1, seed 2098106058 (60 of the 1,547 default setups, on 35 cards) | `seatCount` 2 -> 1 | A friend joined the party while the card was open; the lineup showed both pilots; the match was sized for one. | The seat count was only raised by the controls. A guest arriving redrew the lineup but left the count at what the card opened with, and the launch wrote that count: the spawn ring and the crystal count read it. | When the party outgrows the seat count, the count follows it through its one writer (`SeatCountFollowedTheParty`, same file). Test: `SkimRace_AGuestWhoJoinsAfterTheCardOpened_IsCountedInTheLaunch`. |
| 4 | every card, after the modal was disabled and enabled | (no launch) | Not seen by a player as far as is known. The intensity row, tiles and Start of the next card did nothing. | `OnDisable` unwires the active panel and keeps it; the next card on the same panel was "not a change" and was never wired again. | `SelectLaunchPanel` wires the panel whenever it is not wired. Whether the shipped menu can reach this is for Unity to say (checklist). |

**Second round** (the routes of section 4b, Play Again, and re-opening):

| # | Card, setup, seed | Field | What the player saw | Root cause | Fix |
|---|---|---|---|---|---|
| 5 | Skim Race, random 16, seed 2098106073 (131 of 4,095 setups with the re-open check) | re-opened `humans[0].domain` Gold -> Jade | Launched solo on Gold; the card came back showing them on Jade. | The remembered pick was resolved against the launch's domain COUNT (1 for a solo launch), from when a tile outside the count was dimmed. Every tile the card seats is pickable now and a pick widens the match at the spawn. | Resolved against the teams the card seats (`LaunchPreferenceRules.ResolvePilotDomain`, both callers, the squad's domain too). Test: `SkimRace_APilotWhoLaunchedOnGold_ReopensOnGold`. |
| 6 | Every card (91 of 91), weekly challenge on Ruby | `humans[0].domain` Ruby -> Jade | The challenge's tile lit; the pilot stood, launched and flew on Jade. | The pinned domain was requested in `InitializeDomainSelection`, before the card's commit, and the commit puts every human back on Jade. | Requested after the commit (`RequestChallengeDomain`, `...ShownIsFlown.cs`). Test: `WeeklyChallenge_EveryCard_ShowsLaunchesAndSeatsTheChallengesTerms`. |
| 7 | Every arena card with a guest (21 setups across the four arena cards once the guest claims after the host) | `humans[1].hull` Squirrel -> Meerkat | On the host's panel a guest stood in the hull they walked in with after they had picked another; they flew the one they picked. | Nothing that redraws the lineup hears another pilot's claim land. | The lineup is redrawn when any pilot's claim or hull changes (`RedrawLineupWhenAPilotsHullChanged`). Test: `Regatta_AGuestWhoClaimsAfterTheHost_StandsInTheirHullOnTheHostsLineup`. |
| 8 | Breath button, crossing (43 of 258 breath setups crossed with one seat; 14 launched Broadside with every pilot on one team) | `seatCount` 1 on a card that opens with 2; every pilot on one team in Broadside | "Cross to Broadside" after a solo round launched one pilot alone in a mode that cannot end with one team. | `ScoreboardBreath.Launch` wrote the new card's identity over the old match's roster and nothing else. | A crossing seats at least the card's opening seat count on at least its fewest teams, and a one-team roster's last AI changes team on a card that needs two (`SeatAtLeastTheCardsOpening`, as the Maelstrom does for a one-team field). The next rung replays the match as it was. Test: `BreathButton_FromEveryCard_LaunchesWhatItNamesWithTheMatchJustPlayed`. |

| 9 | Broadside, random 117, seed 1302414222 (seed-7 sweep) | `ai[2].hull` Meerkat -> Angler | An AI put in a hull flew another; an AI nobody picked for flew the picked hull. | The spawn seats the AI in order, and an unpicked seat drew among every free hull, the one picked for a later seat included. In a match the draw is random, so this happened by chance. | A draw leaves the hulls picked for the seats still to come (`HullsADrawMustLeave`, in the spawner's `SeatAIHull`). Test: `Broadside_AHullPickedForALaterAi_IsNotDrawnByAnEarlierOne` (fails with the fix neutralised). |

| 10 | All four arena cards, "the menu's seed lands before Start" | `humans[0].hull` Dolphin -> Squirrel | Claimed a hull; flew the menu's hull. | Start wrote the pilot's own hull but not the shared one (`selectedVesselClass`); the menu's seed had rewritten the shared one, and the scene re-reads the owner's hull from it (`Player.PrepareForNewScene`). The twin of the intensity bug. | Start writes the shared hull too (`SyncLaunchTermsFromRow`). Test: `Regatta_TheMenusHullLandingAfterTheClaim_DoesNotReachTheMatch`. |
| 11 | Any card of a mode the player has not unlocked (rule; not seen on a card in the lists' ordinary route) | intensity 0 | No button lit, a launch at intensity 0. | `LaunchPreferenceRules.ResolveIntensity` with nothing remembered clamped the card's minimum into [minimum, ceiling]; with a ceiling of 0 `Mathf.Clamp` answers the ceiling. | The rule never answers below the card's minimum. Routes: the arcade grid marks such a card locked (`ArcadeExploreView.IsLocked`; whether its press is refused was not traced further), but two routes open a card without asking the progression service: `VoyageView` (its cards are arena cards, which hold the arena intensity anyway) and the return-to-card after a match (`MenuReturnCard` in `ScreenSwitcher`), which a guest reaches after a host's match in a mode the guest has not unlocked. So it was fixed rather than only pinned. |

**Play Again found nothing:** over every launch of the default run and both wide sweeps, the second and third seatings
equal the first (the launch's held domains, the widened domain count and the requested lists all survive the reload).
**The Maelstrom found nothing** in 12 tournaments of three rounds.

The earlier bugs this work started from are held too, each with a control that breaks the chain the way the bug did:
intensity shown 4 and flown 1 (`Control_TheMenusIntensityLandingAfterStart_IsCaught`), a pilot shown on Ruby and flown
elsewhere (`Control_APilotMovedAfterStart_IsCaught`), an AI shown on Gold and flown on Jade
(`Control_AnAiSeatedOffItsShownDomain_IsCaught`), a scoreboard row under another team
(`Control_AScoreboardRowUnderAnotherTeam_IsCaught`). Further controls cover a stale intensity row, an AI's level, the
seat and domain counts, a pilot's hull, an AI's hull, and every field of the comparison.

## 6. Open

1. **A remembered roster of more than three seats can lose its last bots on re-open** on a card whose domain count is
   lower at that moment. This is the only thing `ARCADE_FIDELITY_REOPEN=1` still fails on: 21 of 14,105 setups on 13 cards in the seed-7 sweep (seat count 4 -> 3 fifteen times, 5 -> 3 four times, 7 -> 6 and 6 -> 3 once each), for example Burrow Run seed -1504179530 and Chum seed -19554380.
   It is the bug the sibling branch `claude/arcade-fidelity-s3-realplay` fixed in `RestoreRememberedRoster` (the
   restored bots declare their domains before the seats are counted). Not fixed here, to keep the two branches from
   editing the same lines; the re-open check stays off by default until S3 is merged.
2. **A crossing by humans alone on one team.** Two or three humans who played on one team with no AI, crossing to
   Broadside (which cannot end with one team), launch as one team: there is no AI to move and nothing in the launch
   data says who would change sides (Grizzly Time, breath seed 1854713675). The test lets this one case through.
   Proposal: the breath button does not offer a crossing the roster cannot field, or the arena card's panel opens
   instead of launching.
3. **Merging with S3:** both branches touch `ArcadeGameConfigureModal.cs` in different places. This branch now leaves
   that file 13 lines SHORTER than the trunk (3,560), so S3's 8 lines fit under the size limit.
4. **The runner's default suite list is broken on the trunk** (section 3).
5. **`check_agent_first.py` and `ship/gates.sh` fail on the trunk for files this branch does not touch**
   (`doc_summaries`, `card_short_lines`, `colour_trace`, `colour_grade`, a pilot portrait; five oversize files). Both
   reference compiles pass with this branch's files.

## 7. Not covered, and why

- **A real scene load and a real spawn.** No game scene is loaded and no vessel is spawned. SEATED is the spawner's
  decisions, not its Netcode calls. An unpicked AI hull is seated with the first free hull of the card where a match
  draws at random (held only to the card's list), a scene's own AI templates (`aiInitializeDatas`) are not read, and
  two pilots who walk into an arena card wearing one hull are settled by the spawn against live vessels
  (`ResolveArenaUniqueHull`), which needs spawned vessels. This is S3's ground.
- **Play Again in place.** A mode that replays without reloading its scene keeps its pilots and seats nobody; the
  per-mode reset it runs (`OnResetForReplayCustom`) is each mode's own and needs its scene.
- **The Maelstrom's hub scene.** The controller's draws and launches are real; the hub between them is not loaded, so
  what the hub's own initializer does to a pilot's domain, the READY presses and the round ticket are not run. Needs
  the Maelstrom scene on the runner.
- **The weekly challenge's attempt.** The card's terms are driven; `WeeklyChallengeService` (the attempt clock, the
  spent-attempt gate) is not in the rig, so `BeginAttempt` is not run.
- **A guest's squad, and the Squad vessel mode with saved squads.** A guest's squad domain comes from their own
  machine's squad book (`UGSDataService`); the Squad mode was run with no saved squad (it deals at random then).
- **A draft the humans pick in.** Draft turns here run out on the clock and the host picks for the seat; a pilot
  pressing SELECT on their turn is the same claim path as Pick, but the turn order with real presses is not driven.
- **Which line the breath button shows.** `ScoreboardBreath.Launch` is driven; the choice of step and its text
  (`BreathRules`, `BreathConfigSO`) needs the scoreboard in a scene with the player's progress.
- **The pixels.** SHOWN is the data the widgets were handed (the lit button, the lineup's seats), not a rendered
  frame. The domain tiles' avatar chips are spawned but not read.
- **A second machine.** Guests are Players on the host; what a guest's own panel shows, and the replication to it, is
  not run. A guest's Ready, hull commit, deal request and domain pick are made the way their machine would make them.
- **The real scoreboard and end screen scenes.** REPORTED uses the shared builders every scoreboard draws from; each
  game's own scoreboard wiring is S1's audit.
- **Quest-pinned launches, crew seats, a spectator.**
- **Each mode's own use of intensity.** The chain ends at the value the scene reads (`SelectedIntensity`).
- **Unity itself.** Everything here ran on the no-Unity engine.

## 8. Files

| | |
|---|---|
| `Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityMatrixTests.cs` | The matrix, the named regressions and the negative controls. |
| `Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityRoutesTests.cs` | The same class's second file: weekly challenge, squad, arena hull modes, Maelstrom, breath button. |
| `Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs` | The rig: host, players, sync manager, modal, panels; what a player presses; the stages. |
| `Assets/_Scripts/Controller/Multiplayer/ArcadeLaunchTerms.cs` | The record, `Launched`, `Seated`, `FirstDifference`. |
| `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.ShownTerms.cs` | What the panel shows now, as that record. |
| `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.ShownIsFlown.cs` | Fixes 2, 3, 6 and 7. Fix 1 is `CardSeatsTeam` in `...SeatLineup.cs`, fix 5 in `System/Preferences/LaunchPreference.cs`, fix 8 in `UI/ScoreboardBreath.cs`. |
| `Assets/_Scripts/Controller/Multiplayer/ServerPlayerVesselInitializerWithAI.cs` | The seating statics the test shares with the spawn. |

## 9. Runtime per card (default run: 18 setups a card)

| Card | List | Setups | Launches checked | Starts held | ms |
|---|---|---|---|---|---|
| SkimRace | Arcade | 18 | 24 | 0 | 354 |
| Joust | Arcade | 18 | 23 | 1 | 293 |
| Salvo | Arcade | 18 | 22 | 0 | 286 |
| Switchback | Arcade | 18 | 24 | 0 | 234 |
| Hijack | Arcade | 18 | 27 | 0 | 278 |
| Tollway | Arcade | 18 | 24 | 0 | 395 |
| Headlong | Arcade | 18 | 24 | 0 | 227 |
| Breakwater | Arcade | 18 | 26 | 0 | 236 |
| Skein | Arcade | 18 | 23 | 0 | 342 |
| Bloomrush | Arcade | 18 | 28 | 0 | 266 |
| Redline | Arcade | 18 | 25 | 0 | 348 |
| WreckingBall | Arcade | 18 | 24 | 0 | 297 |
| Scurry | Arcade | 18 | 24 | 0 | 440 |
| Undertow | Arcade | 18 | 19 | 7 | 274 |
| Waystation | Arcade | 18 | 22 | 0 | 264 |
| Dustup | Arcade | 18 | 16 | 8 | 244 |
| Tapestry | Arcade | 18 | 26 | 0 | 275 |
| Sirocco | Arcade | 18 | 23 | 0 | 214 |
| GrizzlyCharge | Arcade | 18 | 22 | 4 | 317 |
| GrizzlyTime | Arcade | 18 | 26 | 0 | 318 |
| Slingshot | Arcade | 18 | 29 | 0 | 304 |
| Warpline | Arcade | 18 | 22 | 0 | 293 |
| ThresherTime | Arcade | 18 | 28 | 0 | 282 |
| Maelstrom | Arcade | 18 | 25 | 1 | 321 |
| WrasseRun | Arcade | 18 | 24 | 0 | 249 |
| BurrowRun | Arcade | 18 | 24 | 0 | 212 |
| ScarabRally | Arcade | 18 | 24 | 0 | 340 |
| SerpentTime | Arcade | 18 | 25 | 0 | 287 |
| BrittleStarTime | Arcade | 18 | 22 | 0 | 243 |
| SerpentHood | Arcade | 18 | 18 | 5 | 313 |
| LanternRun | Arcade | 18 | 24 | 0 | 249 |
| Thornline | Arcade | 18 | 28 | 0 | 347 |
| DecoyRun | Arcade | 18 | 23 | 0 | 253 |
| PerchRun | Arcade | 18 | 25 | 0 | 290 |
| Rampage | Arcade | 18 | 26 | 0 | 379 |
| SlipLine | Arcade | 18 | 26 | 0 | 303 |
| Breach | Arcade | 18 | 27 | 0 | 268 |
| Jackstraw | Arcade | 18 | 20 | 6 | 397 |
| Flatline | Arcade | 18 | 22 | 7 | 466 |
| Kelpwood | Arcade | 18 | 18 | 7 | 366 |
| Corona | Arcade | 18 | 17 | 8 | 306 |
| Harvest | Arcade | 18 | 25 | 0 | 245 |
| Shatterplane | Arcade | 18 | 27 | 0 | 253 |
| Glasshouse | Arcade | 18 | 26 | 0 | 274 |
| Chum | Arcade | 18 | 22 | 0 | 264 |
| Cleave | Arcade | 18 | 26 | 0 | 416 |
| Starweave | Arcade | 18 | 25 | 0 | 329 |
| Haul | Arcade | 18 | 26 | 0 | 296 |
| Hedgerow | Arcade | 18 | 23 | 0 | 273 |
| Longshot | Arcade | 18 | 25 | 0 | 249 |
| Spearline | Arcade | 18 | 24 | 0 | 366 |
| Riposte | Arcade | 18 | 22 | 0 | 349 |
| Palisade | Arcade | 18 | 26 | 0 | 325 |
| Larder | Arcade | 18 | 22 | 2 | 255 |
| Thornbush | Arcade | 18 | 25 | 0 | 278 |
| Lancefall | Arcade | 18 | 24 | 0 | 357 |
| WildlifeLiberation | Arcade | 18 | 24 | 0 | 253 |
| Shockfront | Arcade | 18 | 23 | 5 | 296 |
| Flitstrike | Arcade | 18 | 18 | 6 | 296 |
| Honeycomb | Arcade | 18 | 25 | 0 | 383 |
| Woodpecker | Arcade | 18 | 25 | 0 | 285 |
| Stingherd | Arcade | 18 | 18 | 3 | 285 |
| Trawl | Arcade | 18 | 24 | 0 | 219 |
| DepthCharge | Arcade | 18 | 26 | 0 | 300 |
| IceShelf | Arcade | 18 | 24 | 0 | 236 |
| PodHunt | Arcade | 18 | 16 | 6 | 217 |
| Railrush | Arcade | 18 | 17 | 7 | 365 |
| DogFight | Arcade | 18 | 18 | 9 | 305 |
| Bullrush | Arcade | 18 | 19 | 8 | 307 |
| Windrow | Arcade | 18 | 24 | 0 | 312 |
| Landslide | Arcade | 18 | 25 | 0 | 333 |
| Sentry | Arcade | 18 | 20 | 6 | 359 |
| Warren | Arcade | 18 | 27 | 0 | 299 |
| CaveIn | Arcade | 18 | 22 | 0 | 174 |
| Standoff | Arcade | 18 | 20 | 6 | 216 |
| CleanerRam | Arcade | 18 | 21 | 3 | 272 |
| Reefbuild | Arcade | 18 | 23 | 0 | 178 |
| Blastline | Arcade | 18 | 25 | 0 | 201 |
| Bends | Arcade | 18 | 21 | 2 | 335 |
| Snap | Arcade | 18 | 14 | 11 | 170 |
| DenBuilder | Arcade | 18 | 27 | 0 | 295 |
| Riptide | Arcade | 18 | 26 | 0 | 197 |
| Marionette | Arcade | 18 | 20 | 3 | 270 |
| Gorge | Arcade | 18 | 24 | 0 | 234 |
| Treeline | Arcade | 18 | 23 | 0 | 222 |
| Undermine | Arcade | 18 | 23 | 0 | 285 |
| ScarabScramble | Arcade | 18 | 24 | 0 | 280 |
| AstroLeague | Arena | 18 | 25 | 0 | 346 |
| BroodRush | Arena | 18 | 27 | 0 | 314 |
| Regatta | Arena | 18 | 26 | 0 | 315 |
| Broadside | Arena | 18 | 21 | 4 | 427 |
