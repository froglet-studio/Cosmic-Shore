# Arcade launch fidelity: what the panel shows is what flies (report for Yash)

**From:** a Claude Code session for Yash, 2026-12-13 (three rounds: the second added Play Again, the other launch
routes and fixes 5 to 9; the third the menu's seed, the intensity locks and fixes 10 and 11; the mutation audit then
added three setups a card and two readings, PRESSED and DRAWN: section 4). **Branch:** `claude/gifted-lovelace-i8i86f`
(written on `claude/arcade-fidelity-s2-matrix`, merged there); pull request 2973 into `bleeding-edge` was opened on 2026-12-19,
with `bleeding-edge` merged in first and the matrix run again on that tree (same counts, 0 mismatches). Its review
found one more mismatch the same day, which no setup of the matrix could reach (section 5, row 12); it is fixed and the
matrix holds it now. **Status:**
built and run on the no-Unity runner only. The fixes in the configure modal and the spawner's refactor have **never
run in the Unity editor or on a device**; the checks only Unity can make are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`
("Arcade launch fidelity").

Yash, 2026-12-13: "Whatever is there in the config panel should come in the game. I should not see after the game ends
that I chose one gold, one jade, one ruby, and here it shows I had a teammate of gold and one ruby. I chose no
intensity, it defaulted to 4, I saw it in the UI, but when I'm playing it's intensity 1 ... whenever we make another
100 arcade mini games, we should be able to get fast testing results, headless."

This is the fast layer of that ask: a test matrix that needs no Unity and runs in about a quarter of a second per game.
Two sibling pieces sit beside it: a static audit of every game scene (`ARCADE_CONTRACT.md`) and real play, each game
played from its real panel to the end screen (`ARCADE_REALPLAY_FIDELITY.md`). What the matrix is proven to catch is in
`ARCADE_FIDELITY_MUTATIONS.md`. One command runs all three layers: `python3 Tools/Build/arcade_fidelity.py`.

## 1. In one minute

- **Every card on the Arcade list (87) and the Arena list (4) is opened on the real configure modal and the shipped
  panel prefabs, launched, and checked at four stages, then seated twice more as Play Again.** A card added to either
  list is covered the day it is listed, with no code.
- **21 setups a card by default**, 22 on an arena card (touch nothing; five sequences that broke before; three or
  four the mutation audit asked for; 12 seeded random ones): 1,915 setups, 22.9 s for all 91 cards. The median card
  takes 0.24 s.
- **The other ways into a match are driven too** (second round, section 4b): the weekly challenge on every card, a
  squad taken in, the arena's Pick / Random / Draft / Squad hulls with one to three humans, the Maelstrom's rounds,
  and the end screen's breath button (next rung and crossing) from every arcade card. About 5 s more.
- **Eleven real mismatches were found and fixed**, each kept as a named test (section 5): ten by the matrix, one by
  the review of pull request 2973. A further find was a panel left dead after the modal was switched off and on.
- **Nothing in the launch chain stays open** (section 6): the last case, a crossing by humans alone on one team, is
  closed on 2026-12-19 (the button no longer offers it). The re-open check (a card re-opens on what it was last
  launched with) is on by default since the merge with S3's remembered-roster fix.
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
  Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityRoutesTests.cs \
  Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityHolesTests.cs \
  Assets/_Scripts/Tests/Editor/ScoringRuleFieldedDomainTests.cs Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs
```

(`python3 Tools/Build/arcade_fidelity.py --only matrix` runs these files with the neighbouring rule suites and
reads the result per card.)

The first run builds the engine and the game's scripts (several minutes); after that the whole suite is about 30 s of
tests. It needs the .NET 10 SDK (the runner's header says how to install it). One NUnit case per card, named after the
card, so the result table says which game failed.

| To | Set |
|---|---|
| run one game (a new one, say) | `ARCADE_FIDELITY_CARD=Slingshot` (part of the card asset's name) |
| run more random setups a card | `ARCADE_FIDELITY_SETUPS=150` (default 12, the constant `RandomSetupsPerCard`) |
| use another base seed | `ARCADE_FIDELITY_SEED=7` (default 20261213, the constant `BaseSeed`) |
| skip the check of what a re-opened card shows | `ARCADE_FIDELITY_REOPEN=0` (on by default; it costs nothing measurable: 47.7 s with it and 44.7 s without for the 154-test run, within run-to-run variation) |
| write the run's coverage counts to a file | `ARCADE_FIDELITY_SUMMARY=/path/file.txt` |

A failure reads `card [setup, seed N] STAGE -> STAGE field: expected -> actual`, followed by both stages in full.
The same card, setup count and seed reproduce it exactly: every setup starts from a fresh install's remembered values.

The suite is also listed in `Tools/Build/prisma_edit_mode_tests/suites.txt`. That default list did not build on
`bleeding-edge` from 2026-12-13 (`OfflineSessionTests.cs` uses `[UnityTest]`, `UgsRequestPolicyTests.cs` uses
`LobbyExceptionReason`; neither was in the runner's engine). **Fixed 2026-12-19** in the runner's own shim
(`shim/UnityTest.cs`: a coroutine runner for `[UnityTest]`, one engine frame a yield, and the SDK's
`LobbyServiceException` shape); the engine under `Port/` is unchanged. The list then builds and runs 881 cases: 870
pass, one `[UnityTest]` is a listed engine divergence (`known_divergences.txt`), and 6 party, presence and Sparrow
cases outside this work fail there (`PresencePushTests` 2, `PartyAcceptFlowPlayModeTests`, which needs a built player,
`PartyRecoveryAfterPlayTests`, `PartyPushAndVoidedReadTests`, `SparrowCombatTierTests`).

The full headless check (`python3 Tools/Build/headless_check.py --full`, `Docs/Testing/HEADLESS.md`) is not stopped
by those two files: its EditMode layer leaves out a test file that does not compile on the engine port, names it with
the compiler's error, runs every other test file and judges the result against the merge base. On 2026-12-19, with
`bleeding-edge` merged into this branch, it ran this suite's 120 cases among 7,213 (all 120 passed; nothing regressed
against the merge base), and its harness layer ran `Tools/Build/arcade_fidelity_harness` beside the other harnesses
(135 s, passed).

In the Editor's Test Runner the suite reports itself Ignored: it needs Netcode in Play mode, which edit mode does not
have.

## 4. What a card is put through

| Setup | What it does |
|---|---|
| default | Open the card, touch nothing, Start (an arena card: SELECT VESSEL on the hull shown, then Start). |
| seat count after placing AI | + AI on Gold, Add AI, ✕ the first AI, + AI on Ruby, Start. |
| domain after the bots were drawn | Open (the card draws its default bots), tap Ruby, tap Gold, Start. |
| card A then card B | Open the next card on the list, set its intensity, domain, an AI and Hard, close it; open this card, Start. |
| a pilot moved after Start | Every pilot is written onto another team between Start and the spawn (the 2026-12 Slingshot bug). The launch holds where each pilot stood and the spawn seats them back: SHOWN = SEATED still. Added by the mutation audit (`ARCADE_FIDELITY_MUTATIONS.md`), like the next three. |
| the pilot's hull overwritten while the card is open | Another hull is written over the pilot's while the card is open; Start must commit the hull the panel shows. |
| what was pressed is what is shown | A reading ahead of the four stages, PRESSED -> SHOWN: the intensity, the pilot's team, the card's AI level and each AI's own level are pressed, and the panel must show exactly what was pressed. Comparing stages cannot see a rule the panel and the match both read wrongly. |
| a hull picked for each AI (arena cards) | Each AI seat is put in a hull of its own; each must be shown, launched and seated in it. |
| the menu's seed lands before Start | Set the card's highest intensity, step the hull (arena), add an AI, claim the hull (arena); then the menu's own seed of the shared fields lands (intensity 1, the menu's hull, a seat count of 1, the arena flags), as it does on its own schedule; Start. Added after a mutation showed the matrix blind here (section 4c). |
| launch, menu, launch untouched | Set intensity to the card's highest, Ruby, + AI on Gold, Hard; Start; back through the menu (which re-seeds intensity to 1); the card re-opens on its remembered values (checked equal to the launch) and is started untouched. |
| random 0 .. N-1 | A seeded unlock ceiling for the card (everything, or a new player's level 3; a second launch may find it lowered); a seeded party of 1 to 3 humans; one time in four another card is opened and pressed first; then one or two launches, each after 0 to 7 random presses (intensity, own domain by tile or seat card, + AI on a tile, Add AI, ✕, move an AI, every AI's level, one AI's level, a guest's domain, the arena's vessel arrows for the pilot or the picked AI, a guest joining, a guest leaving, the Vessels row's mode, the menu's seed landing) or, for a second launch, untouched. |

A Start that the panel rightly holds (a mode that needs two teams, with everyone on one) is counted and checked to have
written nothing.

**On every launch, DRAWN = SHOWN** (added by the mutation audit): SHOWN is the modal's seat model; DRAWN is what
the lineup's pedestals draw from it, read off the widgets: each seat's team tint, an AI's level line and the hull
icon. A pedestal drawn in another team's colour fails the launch (`DrawnMismatch`; the control is
`Control_APedestalDrawnOffItsSeat_IsCaught`, and `Drawn_IsReadOnEveryKindOfPanel` fails when a reading goes
blind). And once for every scoring rule in the game: the rows a mode's own rule builds for the end screen carry
each pilot's own team (`EveryScoringRule_BuildsEachPilotsRowUnderTheirOwnTeam`).

**On every launch, nobody stands on a team the card does not seat** (added 2026-12-19, section 5 row 12): every
pilot and AI SHOWN on the panel and SEATED by the spawn is on one of the card's own teams, its first
`MaxDomainsAllowed` of Jade, Ruby, Gold (`TeamMismatch`). The four stages can agree with each other on a team the mode
never scores, so the chain alone does not hold this. The Maelstrom's rounds and the crossing were already held to the
dealt card's teams (`CardLimitsMismatch`).

**The default run** (seed 20261213, 12 random setups a card), by the official command:

| | |
|---|---|
| cards | 91 (87 Arcade, 4 Arena) |
| setups | 1,915 |
| launches checked through all four stages and two rematches | 2,399 |
| Starts held by the one-team rule | 135 |
| runtime, all 91 card cases | 22.9 s (median card 0.24 s, slowest 0.66 s) |
| the route tests (4b) | 2.9 s together |
| the named tests and controls | about 1 s together |
| result | 121 of 121 cases pass (175 of 175 with the neighbouring rule suites the one-command tool adds; 120 and 173 before the fix of 2026-12-19, which adds a test to each) |

**The wide sweep**, run before the mutation audit's setups were added (this branch with
`claude/gifted-lovelace-i8i86f` at ee29956059, S3's remembered-roster fix included; 150 random setups a card, seed
20261213, re-open check on): 14,196 setups, 20,035 launches, 4.3 min, 117 of 117 cases pass. No launch differed from
its panel, its seating, its scoreboard, its rematches or, re-opened, from what was launched. Before the merge the same
sweep failed only on the remembered rosters (6 of 14,196 here, 21 of 14,105 on seed 7).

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
fix is taken out (checked for the first three: all three fail with the fixes disabled). Row 12 is the exception: the
review of pull request 2973 found it, and the paragraph under the table says why the matrix had not.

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
| 12 | Astro League, opened on a lineup an older build saved (found by the review of pull request 2973 on 2026-12-19, the Codex bot; no setup of the matrix: see below) | `ai[1].domain` Gold, on a card that seats Jade and Ruby | A host who had put an AI on Gold on Astro League on a `bleeding-edge` build from 2026-12-12 or later (the panel there offers that tile, and since that day a placement made by hand is saved as one) opened the card again on this branch: the lineup showed the AI on Gold beside a panel with no Gold tile, and the match seated it on Gold, a team the mode never scores. | `RestoreRememberedRoster` put a by-hand placement back wherever it stood. `ResolveAiPlacements` was given the free seats and not the card's teams; the reconcile never moves a by-hand seat; the spawn honours a placed domain past the domain count. | `LaunchPreferenceRules.ResolveAiPlacements` takes the card's teams (`TeamsOnCard`), as `ResolvePilotDomain` does for the pilot. A seat saved on a team the card does not seat is kept and comes back as a default seat, which the panel deals among the card's teams: the roster keeps its size. Tests: `AstroLeague_ARememberedAiOnATeamTheCardCannotSeat_ComesBackOnATeamItSeats` and the pure rule `AiPlacements_OnATeamTheCardDoesNotSeat_ComeBackAsDefaultSeats`. Every launch is now also held to the card's own teams (`TeamMismatch`, section 4). |

| 13 | Slingshot, + AI on Jade, then the pilot takes Gold (Bidipta, 2026-12-30; no setup of the matrix) | `ai[0].domain` Ruby -> Jade, on the panel and in the match | Chose three teams for three pilots; got two on Jade and one on Gold. | Jade and Ruby held no human and tied; the seat rule did not look at AI placed by hand, so the card's own AI left Ruby for Jade. | AI placed by hand settle a tie (`ArcadeSeatTerms.ResolveDefaultSeats`). Tests: `Slingshot_AnAiPutOnJade_ThenThePilotTakesGold_ThreePilotsStandOnThreeTeams`, `DefaultSeatsFollowHumansTests`. |
| 14 | Slingshot, a host whose party list still says it is a guest (found by reading, 2026-12-30; not seen in a play test) | the AI seats, the seat count and the held domains of the match before | A match on the last match's AI seats. | The launch data was written only when the party list named this machine the host; the server loads the match either way. | A Netcode server always writes the launch (`IsLaunchAuthority`). Test: `Slingshot_AHostWithAStalePartyList_StillLaunchesWhatThePanelShows`. |

**Why the matrix had not found row 13.** The panel redrew the hop, so SHOWN, LAUNCHED and SEATED agreed: the seats were
the wrong ones to show.

**Why the matrix had not found row 12.** Two reasons, both closed. Every setup starts from a card nobody has launched
or from a launch the current panel made, and the current panel cannot put an AI on a team the card does not seat: no
setup opened a card on a record only an older build could have written. And the chain compares the stages with each
other: SHOWN, LAUNCHED, SEATED and REPORTED all said Gold, so nothing differed. Reproduced before the fix: the named
test failed with "the panel shows an AI on a team it does not offer ... But was: Gold", and with the panel-stage rule
switched off the launch ran on to "SEATED ai[1].domain: Gold is not a team of this card". The other three values a
record holds were already held to the card when it is opened: the intensity to the card's range and the player's
unlocks, the pilot's team to `TeamsOnCard`, the hull to the card's hulls.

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

1. *(Closed by the merge.)* A remembered roster of more than three seats lost its last bots on re-open; S3 fixed it
   in `RestoreRememberedRoster`, the fix is in this branch since the merge, and the re-open check is on by default.
2. *(Closed 2026-12-19.)* **A crossing by humans alone on one team.** Two or three humans who played on one team
   with no AI, crossing to Broadside (which cannot end with one team), launched as one team: there was no AI to move
   and nothing in the launch data says who would change sides (Grizzly Time, breath seed 1854713675). The first
   proposal is what landed: the breath button does not offer a crossing the roster cannot field
   (`ScoreboardBreath.CanField`; the button then offers the next rung or the daily job, as `BreathRules.Choose` does
   for a locked crossing). On the trunk of 2026-12-19 the matrix reaches it from Decoy Run (breath seed 678274757)
   and Shatterplane (breath seed 1760762088), two humans on Ruby; with the check removed both fail. The breath test
   now holds the offer itself: every other roster is offered its crossing,
   and this one is not (`BreathButton_FromEveryCard_LaunchesWhatItNamesWithTheMatchJustPlayed`, "offered").
3. *(Done.)* Merged with S3 through the parent branch; `ArcadeGameConfigureModal.cs` is 3,434 lines.
4. *(Closed 2026-12-19.)* **The runner's default suite list was broken on the trunk** (section 3): it builds again
   through the runner's shim; six cases outside this work fail there, listed in section 3.
5. **`check_agent_first.py` and `ship/gates.sh` fail on the trunk for files this branch does not touch**
   (`doc_summaries`, `card_short_lines`, `colour_trace`, `colour_grade`, a pilot portrait; on the final tree seven
   oversize files and one string-named lookup). Both reference compiles pass with this branch's files.
   On 2026-12-19, with `bleeding-edge` merged in: four gates fail (`card_short_lines`, `colour_trace`,
   `colour_grade`, `author.py --check`; `doc_summaries` passes now), and the headless check re-ran each on the merge
   base and found all four failing there too, none introduced by this branch. `check_agent_first.py` names six
   oversize files and one string-named lookup, none of them a file this branch changes. Both reference compiles pass.

**"The panel said intensity 4, it played intensity 1" (Bidipta, 2026-12-30, Slingshot; Bidipta and Yash, 2026-12-31,
Scarab Rally, "we just clicked Start"). One way it happens was found and is closed; whether it is what they hit is not
proven.** Until row 14's fix (in `Ys-work` since 2026-12-31 00:53 UTC) a host whose party list named it somebody's
guest skipped the whole launch write at Start. If the shared intensity had been put back to 1 while the card was open,
the match launched on that 1: `SHOWN -> LAUNCHED intensity: 4 -> 1`, reproduced on the rig with the fix taken out.
Both conditions are needed. With the fix in, Start always writes what the panel shows.

- Test: `ScarabRally_ReopenedOnFour_AndStartedUntouched_LaunchesFour`, four cases (the menu's seed while the card is
  open or not, the party list stale or not). All pass on `Ys-work`; the case with both fails without the fix.
- Real play on Amoebius, `Ys-work` a45b11ee63, a card remembered at 4 and started untouched, from a fresh start and
  again after returning to the menu from that match: shown, launched and seated all 4, both times.
- Not known: what put the 1 back while their card was open, and whether their party list was stale. No uploaded match
  shows it. Yash's Scarab Rally of 2026-12-31 00:09:51 IST is recorded at 4 and was built at 4 (13 rings a lap, mouth
  radius 22). An earlier trace, Yash's Slingshot of 2026-12-30 05:29:06 (`158e20e540`), has intensity 1 and no record
  of what the panel showed.
- If it is seen again on a build with the fix: the pause menu's setup line names the match's intensity, and the load
  report's marks "Panel at Start: ..." and "Launched: ..." (`ArcadeGameConfigureModal.LaunchRecord.cs`) say which side
  was wrong. A load report with no "Panel at Start" mark was launched by another route (the end screen's breath
  button, a replay, a voyage).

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
| `Assets/_Scripts/Tests/Editor/ArcadeLaunchFidelityHolesTests.cs` | The same class's third file: the setups and readings the mutation audit asked for (a pilot moved after Start, the hull overwritten, PRESSED -> SHOWN, a hull for each AI, DRAWN = SHOWN, every scoring rule's rows). |
| `Tools/Build/arcade_fidelity_mutations.py` | The mutation audit: breaks the launch chain one line at a time and records whether the matrix notices (`ARCADE_FIDELITY_MUTATIONS.md`). |
| `Assets/_Scripts/Tests/Editor/ArcadeLaunchRig.cs` | The rig: host, players, sync manager, modal, panels; what a player presses; the stages. |
| `Assets/_Scripts/Controller/Multiplayer/ArcadeLaunchTerms.cs` | The record, `Launched`, `Seated`, `FirstDifference`. |
| `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.ShownTerms.cs` | What the panel shows now, as that record. |
| `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.ShownIsFlown.cs` | Fixes 2, 3, 6 and 7. Fix 1 is `CardSeatsTeam` in `...SeatLineup.cs`, fix 5 in `System/Preferences/LaunchPreference.cs`, fix 8 in `UI/ScoreboardBreath.cs`. |
| `Assets/_Scripts/Controller/Multiplayer/ServerPlayerVesselInitializerWithAI.cs` | The seating statics the test shares with the spawn. |

## 9. Runtime per card (default run: 21 setups a card, 22 on an arena card)

| Card | List | Setups | Launches checked | Starts held | ms |
|---|---|---|---|---|---|
| SkimRace | Arcade | 21 | 27 | 0 | 271 |
| Joust | Arcade | 21 | 26 | 1 | 258 |
| Salvo | Arcade | 21 | 25 | 0 | 225 |
| Switchback | Arcade | 21 | 27 | 0 | 357 |
| Hijack | Arcade | 21 | 30 | 0 | 282 |
| Tollway | Arcade | 21 | 27 | 0 | 296 |
| Headlong | Arcade | 21 | 27 | 0 | 263 |
| Breakwater | Arcade | 21 | 29 | 0 | 229 |
| Skein | Arcade | 21 | 26 | 0 | 223 |
| Bloomrush | Arcade | 21 | 31 | 0 | 222 |
| Redline | Arcade | 21 | 28 | 0 | 245 |
| WreckingBall | Arcade | 21 | 27 | 0 | 215 |
| Scurry | Arcade | 21 | 27 | 0 | 323 |
| Undertow | Arcade | 21 | 22 | 7 | 232 |
| Waystation | Arcade | 21 | 25 | 0 | 220 |
| Dustup | Arcade | 21 | 19 | 8 | 210 |
| Tapestry | Arcade | 21 | 29 | 0 | 239 |
| Sirocco | Arcade | 21 | 26 | 0 | 194 |
| GrizzlyCharge | Arcade | 21 | 25 | 4 | 289 |
| GrizzlyTime | Arcade | 21 | 29 | 0 | 274 |
| Slingshot | Arcade | 21 | 32 | 0 | 276 |
| Warpline | Arcade | 21 | 25 | 0 | 258 |
| ThresherTime | Arcade | 21 | 31 | 0 | 259 |
| Maelstrom | Arcade | 21 | 28 | 1 | 661 |
| WrasseRun | Arcade | 21 | 27 | 0 | 205 |
| BurrowRun | Arcade | 21 | 27 | 0 | 215 |
| ScarabRally | Arcade | 21 | 27 | 0 | 255 |
| SerpentTime | Arcade | 21 | 28 | 0 | 253 |
| BrittleStarTime | Arcade | 21 | 25 | 0 | 189 |
| SerpentHood | Arcade | 21 | 21 | 5 | 297 |
| LanternRun | Arcade | 21 | 27 | 0 | 183 |
| Thornline | Arcade | 21 | 31 | 0 | 280 |
| DecoyRun | Arcade | 21 | 26 | 0 | 263 |
| PerchRun | Arcade | 21 | 28 | 0 | 240 |
| Rampage | Arcade | 21 | 29 | 0 | 351 |
| SlipLine | Arcade | 21 | 29 | 0 | 210 |
| Breach | Arcade | 21 | 30 | 0 | 214 |
| Jackstraw | Arcade | 21 | 23 | 6 | 219 |
| Flatline | Arcade | 21 | 25 | 7 | 227 |
| Kelpwood | Arcade | 21 | 21 | 7 | 174 |
| Corona | Arcade | 21 | 20 | 8 | 169 |
| Harvest | Arcade | 21 | 28 | 0 | 174 |
| Shatterplane | Arcade | 21 | 30 | 0 | 239 |
| Glasshouse | Arcade | 21 | 29 | 0 | 219 |
| Chum | Arcade | 21 | 25 | 0 | 193 |
| Cleave | Arcade | 21 | 29 | 0 | 346 |
| Starweave | Arcade | 21 | 28 | 0 | 228 |
| Haul | Arcade | 21 | 29 | 0 | 211 |
| Hedgerow | Arcade | 21 | 26 | 0 | 210 |
| Longshot | Arcade | 21 | 28 | 0 | 205 |
| Spearline | Arcade | 21 | 27 | 0 | 272 |
| Riposte | Arcade | 21 | 25 | 0 | 258 |
| Palisade | Arcade | 21 | 29 | 0 | 219 |
| Larder | Arcade | 21 | 25 | 2 | 184 |
| Thornbush | Arcade | 21 | 28 | 0 | 196 |
| Lancefall | Arcade | 21 | 27 | 0 | 237 |
| WildlifeLiberation | Arcade | 21 | 27 | 0 | 243 |
| Shockfront | Arcade | 21 | 26 | 5 | 288 |
| Flitstrike | Arcade | 21 | 21 | 6 | 271 |
| Honeycomb | Arcade | 21 | 28 | 0 | 336 |
| Woodpecker | Arcade | 21 | 28 | 0 | 218 |
| Stingherd | Arcade | 21 | 21 | 3 | 237 |
| Trawl | Arcade | 21 | 27 | 0 | 168 |
| DepthCharge | Arcade | 21 | 29 | 0 | 238 |
| IceShelf | Arcade | 21 | 27 | 0 | 238 |
| PodHunt | Arcade | 21 | 19 | 6 | 208 |
| Railrush | Arcade | 21 | 20 | 7 | 343 |
| DogFight | Arcade | 21 | 21 | 9 | 309 |
| Bullrush | Arcade | 21 | 22 | 8 | 274 |
| Windrow | Arcade | 21 | 27 | 0 | 227 |
| Landslide | Arcade | 21 | 28 | 0 | 249 |
| Sentry | Arcade | 21 | 23 | 6 | 220 |
| Warren | Arcade | 21 | 30 | 0 | 270 |
| CaveIn | Arcade | 21 | 25 | 0 | 230 |
| Standoff | Arcade | 21 | 23 | 6 | 279 |
| CleanerRam | Arcade | 21 | 24 | 3 | 296 |
| Reefbuild | Arcade | 21 | 26 | 0 | 233 |
| Blastline | Arcade | 21 | 28 | 0 | 398 |
| Bends | Arcade | 21 | 24 | 2 | 247 |
| Snap | Arcade | 21 | 17 | 11 | 240 |
| DenBuilder | Arcade | 21 | 30 | 0 | 312 |
| Riptide | Arcade | 21 | 29 | 0 | 228 |
| Marionette | Arcade | 21 | 23 | 3 | 242 |
| Gorge | Arcade | 21 | 27 | 0 | 201 |
| Treeline | Arcade | 21 | 26 | 0 | 187 |
| Undermine | Arcade | 21 | 26 | 0 | 188 |
| ScarabScramble | Arcade | 21 | 27 | 0 | 370 |
| AstroLeague | Arena | 22 | 29 | 0 | 263 |
| BroodRush | Arena | 22 | 31 | 0 | 286 |
| Regatta | Arena | 22 | 30 | 0 | 263 |
| Broadside | Arena | 22 | 25 | 4 | 250 |
