# Arcade real-play fidelity: what the launch panel shows against what plays (2026-12-13)

For Yash, who asked: "whatever is there in the config panel should come in the game. I should not see after the game
ends that I chose one gold, one jade, one ruby, and here it shows I had a teammate of gold and one ruby. I chose no
intensity, it defaulted to 4, I saw it in the UI, but when I'm playing it's intensity 1."

Branch `claude/gifted-lovelace-i8i86f` (pull request 2973 into `bleeding-edge` was opened on 2026-12-19). How the run works and how to run it:
`Docs/LAUNCH/SMOKE_TEST.md`, "The fidelity run". This file is the results of the slowest of three layers; the other
two have their own reports: the static contract (`ARCADE_CONTRACT.md`) and the launch matrix
(`ARCADE_LAUNCH_FIDELITY.md`, and `ARCADE_FIDELITY_MUTATIONS.md` for what the matrix is proven to catch). One command
runs all three: `python3 Tools/Build/arcade_fidelity.py` (`Docs/claude/TESTING_AND_CI.md`).

## 1. In one minute

- **Built:** a fidelity run inside the mode smoke test. Each card is launched from its REAL launch panel four times:
  with nothing pressed (and then Play Again), twice after seeded-random presses on the panel's own controls, and once
  more after the card is opened again (the remembered setup). Four stages are recorded with the same fields: what the
  panel SHOWED at Start, what was LAUNCHED (`GameDataSO`), what the match SEATED, what the end screen REPORTED. Any
  difference from shown fails the setup and names card, setup, seed, stage, field and both values.
- **Really played, on Amoebius** (the game's own `Assets/_Scripts` on Froglet's engine, headless, offline; there is no
  Unity in these sessions): **every playable card, 90 cards x 4 setups = 360 setups**, on three cloud machines at
  once, in 56, 64 and 80 minutes for their 30 cards each. 1,433 presses on the panels' own buttons, across intensities
  1 to 4, 1 to 8 seats, all three teams for the pilot and all four AI levels.
- **Result: 0 mismatches.** In all 360 setups what was launched and what the match seated equal what the panel showed.
  The end screen was read in all 360 and equals it in all of them. Play Again seated the same match in all 90 default
  setups (on the four arena cards an AI nobody had picked a hull for was dealt another hull: 3.2). All 90 re-opened
  cards came back on the last launch's intensity, seat count and own team. 349 of the 360 are clean in the strict
  sense; the other 11 logged an error during the match (4.5), with every stage still equal.
- **Not played in Unity.** The Unity side (the same runtime code, ticked by `ModeSmokeLauncher`) passes the reference
  compile for the player and editor configurations and its verdict has EditMode tests; nobody has entered Play with
  it. The steps are the 2026-12-13 "Arcade real-play fidelity" entry of `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
- **Neither of the two cases quoted above reproduced in real play** on the tree of 2026-12-13. The intensity case
  ("shown 4, played 1") had been fixed on bleeding-edge before this work by the launch-time intensity write, and the
  launch matrix now fails on every card if that line is lost. The team case did show up in the matrix in other
  sequences (a tapped team the match did not seat) and is fixed there (`ARCADE_LAUNCH_FIDELITY.md`, section 5). Real
  play found one defect of its own, fixed here (3.1), and leaves two decisions for their owners (3.2, 3.3).

## 2. What was run, and what was only compiled

| | Where | What | Result |
|---|---|---|---|
| **The whole roster** | Amoebius, three machines, 3 players each, match budget 90 game seconds (a race keeps 600) | 90 cards x (default with Play Again + 2 random + remembered) = 360 setups; the three parts took 4,780 s, 3,807 s and 3,384 s. 25 cards were then played again, and their rows below come from the second play: 21 of the 24 race cards, on the tree with the race fix (84 setups; the other three had finished by themselves with nothing raised), Grizzly Charge and Astro League, Tollway and Wrecking Ball with a 30-game-second match, and Redline a third time with a limit of 1,800 s a setup | **0 mismatches.** 360 of 360: shown = launched = seated. End screen read in 360: = shown in all 360. Play Again: 90 of 90 seated the same match (4 dealt an unpicked hull again, 3.2). Re-opened: 90 of 90 kept. 349 of 360 clean; the other 11 are not mismatches: each logged an error during its match (Breakwater 3, GrizzlyTime 4, Regatta 2, Salvo 2; 4.5) |
| **The final tree** (`ebb982a1eb`; only docs changed after it) | Amoebius, one machine, two players at a time, default budget (600 game seconds). Run by the one command, `python3 Tools/Build/arcade_fidelity.py --realplay`, after its contract layer (0 new findings, 2.5 s) and its matrix layer (1,915 setups, 2,399 launches, 0 mismatches, 77 s) | The six quick cards (Skim Race, Joust, Switchback, Bloomrush, Riposte, Regatta) x (default with Play Again + 1 random) = 12 setups, 721 s with the player's build | **12 of 12 clean:** 0 mismatches, none unfinished, no error logged. 11 matches ended by themselves; Riposte `r1` (seed 20358214) was ended by the run at the budget. Play Again dealt Regatta's unpicked Ruby AI another hull (Thresher, then Shrike; 3.2). The same set on the run's first build took 436 s: 11 clean, and that rematch difference, which failed the setup at the time |
| Wide set (before the remembered-roster fix landed everywhere) | Amoebius, default budget (600 game seconds) | 20 cards x 4 setups = 80 setups, 88 minutes, 336 presses | 80 of 80: shown = launched = seated. 55 reached the end screen: = reported in all 55. 25 matches did not end by themselves (section 4). Findings 3.1, 3.2, 3.4 |
| First pass of the other cards | Amoebius, default budget | 70 cards x 3 setups (default, 1 random, remembered) = 210 setups, three machines, before the fixes of 3.4 and section 4 | 210 of 210: shown = launched = seated; no stage or rematch mismatch. 5 remembered own-team differences (3.4, fixed since). 44 setups with no end screen: 38 matches that did not end by themselves (4.1), 6 whose frames crawled (4.3) |
| Unity editor / batchmode | not run | no Unity in the sessions | reference compile only (player, editor: no errors in project code) |
| `smoke_report.py self-test` | local | a faithful setup passes; the spoiled ones fail and name their field; a setup never read or never run fails; a hull nobody picked that Play Again deals again passes and is listed | pass |
| `RealPlayCompareTests` (11 tests: the verdict, with the reported cases as negative controls) | no-Unity runner (`Tools/Build/prisma_edit_mode_tests/run.sh`) | `DOTNET10_ROOT=$HOME/.dotnet10 bash Tools/Build/prisma_edit_mode_tests/run.sh Assets/_Scripts/Tests/Editor/RealPlayCompareTests.cs` | 11 of 11 pass. Not yet run in the Unity Test Runner |
| `RealPlaySmokeEntryTests` (4 tests: the fidelity check on `ModeSmokeResult`) | not run | needs `CosmicShore.Editor`, so the Unity Test Runner | compiled only |
| `realplay_amoebius.py self-test` | local | a clean Amoebius entry is written `passed`, spoiled ones `failed`; a race keeps its budget; a control port in use is seen | pass |

The whole-roster sweep replaces the earlier runs as the record: their per-card tables are no longer kept here, only
their totals above and the findings they led to. The sweep was played on commits `91abe0125e`, `dda55faf83` and
`ba6a8e03d2` and the replays on `f1cb49f2b8` and later. Between those commits only the run's own code changed
(`Assets/_Scripts/System/RealPlayFidelity/`, the runner and the report tool); the game's code is the same in all.

### Every card

All 90 cards are in the appendix, with what each panel showed. This table lists only the cards that have a setup
that is not clean, and the total. "Clean" is the whole verdict: every stage read, every stage equal to what the
panel showed, the rematch and the re-opened card included, and no error logged by the match. "Ended by the run"
counts the setups whose match had not ended by itself after 90 game seconds and was ended through the game's own
turn-end event so the end screen could be read (section 4): counted, not failed. None of the rows below is a
mismatch.

| Card | Setups | Clean | Ended by the run | Mismatches by field |
|---|---|---|---|---|
| Breakwater | 4 | 1 | 0 | - |
| GrizzlyTime | 4 | 0 | 0 | - |
| Regatta | 4 | 2 | 0 | - |
| Salvo | 4 | 2 | 3 | - |
| **all 90 cards** | **360** | **349** | **228** | |

| Card | Setup | Seed | Not counted clean because |
|---|---|---|---|
| Breakwater | default | - | 2 error(s) logged |
| Breakwater | r1 | 20311214 | 3 error(s) logged |
| Breakwater | remembered | - | 1 error(s) logged |
| GrizzlyTime | default | - | 1 exception(s) logged |
| GrizzlyTime | r1 | 20324214 | 1 exception(s) logged |
| GrizzlyTime | r2 | 20324215 | 1 exception(s) logged |
| GrizzlyTime | remembered | - | 1 exception(s) logged |
| Regatta | r1 | 20317214 | 1 error(s) logged |
| Regatta | remembered | - | 1 error(s) logged |
| Salvo | default | - | 5 error(s) logged |
| Salvo | r2 | 20305215 | 1 error(s) logged |

## 3. Findings

### 3.1 FIXED: a remembered roster lost a seat

- **Seen:** Skim Race, seed 20294215 (`r2`): launched with AI on Ruby, Jade and Gold (four seats). The next open
  (`remembered`) showed three seats: Ruby and Jade. What it showed was what played, so the four stages agreed; the
  run's remembered check (the panel must re-open on the last launch's intensity, seat count and own team) named it:
  `remembered seatCount: shown '4', actual '3'`.
- **Root cause:** `ArcadeGameConfigureModal.RestoreRememberedRoster` read `MatchSeatCeiling` (and then set the seat
  count) before the remembered bots had declared their domains. Both are capped at three a team of the domain count
  they find (`SO_ArcadeGame.TeamSeatCap`), and a card opened solo starts on ONE domain, so the ceiling was three and
  the last bot was cut. A live Add AI raises the domain count first; the restore did not.
- **Fix:** the restore raises the domain count to cover the remembered placements (never past the card's own teams)
  before it reads the ceiling. In the whole-roster sweep the same seed re-opens with all four seats, and all 90
  re-opened cards came back on the last launch's intensity, seat count and own team.
  Unity check: step 7 of the checklist entry.

### 3.2 LISTED, not failed (a decision): Play Again deals an unpicked arena AI another hull

- **Seen:** on an arena card, an AI seat nobody picked a hull for (the panel draws no hull icon on it) flew one hull
  in the first match and another after Play Again. Team and level were unchanged. In the plays kept here it happened
  on the default setup of all four arena cards: Astro League (Scarab, then Swordfish), Brood Rush (Shrike, then
  Rhino), Regatta (Scarab, then Serpent), Broadside (Meerkat, then Stoat); each time the Ruby AI at Medium.
- **Where:** the replay reloads the scene (`MultiplayerMiniGameControllerBase.ExecuteSceneReloadReplay`), the AI
  seats are spawned again, and `ServerPlayerVesselInitializerWithAI.ResolveAIVesselType` draws an unpicked arena seat
  from `PickAIVesselType` (a `Random.Range`) again. Nothing holds the first deal.
- **How the run judges it:** the panel showed no hull for that seat, so no hull the player saw was contradicted. After
  Play Again the run still holds every team, every level and every hull the panel DID show; a hull it never showed
  may be dealt again, and the setup is listed under the tables ("Play Again dealt ... another hull"), not failed
  (`RealPlayCompare.DiffRematch`, `smoke_report.py rematch_diff`; both have the negative controls: a shown hull that
  changes, or a dealt seat that changes team, still fails).
- **The decision (Garrett, the arena's owner):** should a rematch keep the hulls of the first deal? If yes: write the
  first deal into `GameDataSO.RequestedAIVessels` when the seats are first made, and delete the dealt-again exception
  in the two places above; the run then fails on any rematch that changes a hull.

### 3.3 OPEN (a rule that is not enforced): more than three AI on one team

- **Seen:** Regatta, seed 20317215 (`r2`): the panel let five AI onto Ruby (one human on Jade, one AI on Gold), and
  the match seated exactly that. Faithful, so not a mismatch. The same card's `r1` (seed 20317214) put four AI on
  Ruby, and Wildlife Liberation, seed 20301215 (`r2`), put five AI beside the pilot on Jade: six on one team of an
  eight-seat match. Each was seated as shown and came back the same when the card was opened again.
- **Where:** "at most three a team" (`SO_ArcadeGame.MaxPerTeam`, Garrett 2026-11-17) is applied as a TOTAL
  (`TeamSeatCap(teams)` = 3 x teams) by `MatchSeatCeiling` and `HandlePlayerCountSelected`; `AddAiToDomain` and
  `MoveAiToDomain` do not count the seats already on the team they add to.
- **Not changed here:** refusing the fourth seat on a team changes what the panel lets a host build. It is Garrett's
  rule and the launch panel owner's control.

### 3.4 FIXED by the launch matrix: the pilot's own team was not remembered past the domain count

- **Seen in the wide set:** Scarab Scramble, seed 20304215 (`r2`): the pilot pressed Gold on the seat card while the
  card's domain count was two, flew Gold (shown, launched, seated agreed), and the re-opened card put them on Jade.
- **Fixed** by the matrix's fix 5 (`ARCADE_LAUNCH_FIDELITY.md`: the remembered pick is resolved against the teams the
  card seats, not the last launch's domain count; `LaunchPreferenceRules.ResolvePilotDomain`). **On the final tree the
  same seed re-opens on Gold.**
- **Still by design:** each AI's own level and an ally's picked hull are not remembered; they come back as the card's
  level and an unpicked hull (`RestoreRememberedRoster` says so), so the remembered setup compares the intensity, the
  seat count and the pilot's own team only.

### 3.5 Noted in passing

- `PlayerScoreCard.SetLocal` appends the literal " (you)" to the local pilot's name: a player-facing string in code,
  against the text rule. It is one named constant with the same wording (`LocalSuffix`); giving it an authored field
  is its owner's change.
- The wide set's driver once had a press on a team tile's + AI accepted with nothing added (a full house; the refusal
  is logged on the ArcadeLaunch channel only). By reading, the panel hides a tile's + AI when no seat is spare
  (`ArcadeLaunchPanel.SetSeatSummary`), and the driver presses only what is shown and interactable; it did not happen
  again in the whole-roster sweep. Not reproduced, so not acted on.
- Brood Rush, seed 20299215 (`r2`): the pilot and the one AI are both on Jade and nobody opposes them. The panel
  offered Start and the match played as shown. The one-team rule (`ArcadeGameConfigureModal.NeedsTwoTeams`) holds
  Start only for the modes that cannot end without an opponent, and Brood Rush is not one of them. Whether an arena
  game balanced on net control of space should start with one team is its owner's call (Garrett).
- A re-opened card gives every AI one level, by design (3.4). Which level differs by card: Landslide's Legendary,
  Hard and Easy came back as three Easy, Blastline's Medium and Hard as two Hard, Sentry's Legendary and Easy as two
  Medium. It is whatever the card's every-AI level row last held; not traced further.

### 3.6 Each finding, classified

| Finding | What it is | What a player sees | Reproduces from its seed? |
|---|---|---|---|
| 3.1 remembered roster lost a seat | A defect in the game's launch chain: `ArcadeGameConfigureModal.RestoreRememberedRoster` (in `ArcadeGameConfigureModal.RememberedSetup.cs`). FIXED | Launch a solo card with AI on three teams (four seats); open it again: one AI is gone | Yes: Skim Race seed 20294215, three seats before the fix, four after it and in the whole-roster sweep |
| 3.2 rematch deals another hull | The game's own behaviour, not an Amoebius artefact (the hull is drawn in `ServerPlayerVesselInitializerWithAI.PickAIVesselType`, game code, on the replay's scene reload). A design decision, not a launch-chain defect. LISTED | After Play Again on an arena card, an AI whose hull nobody picked flies a different hull | By chance: the draw is random, so a default setup of an arena card shows it in some runs and not in others |
| 3.3 more than three AI on one team | The game's panel rule (`AddAiToDomain`, `MoveAiToDomain`): faithful, so not a mismatch. A rule decision. OPEN | The host can stack a team past three; the match seats it | Yes: Regatta seeds 20317214 and 20317215 built the same rosters in every run they were played in; Wildlife Liberation seed 20301215 |
| 3.4 own team not remembered past the domain count | A defect in the game's restore rule (`LaunchPreferenceRules.ResolvePilotDomain`). FIXED by the matrix's fix 5 | Pick Gold on a two-team card, play, open the card again: you are on Jade | Yes before the fix (Scarab Scramble seed 20304215); in the whole-roster sweep the same seed re-opens on Gold |
| 4.1 matches that do not end by themselves | For five score modes, a limit of the run: the pilot's seat is handed to the stock autopilot, and the mode arms its own scoring pilot only on seats created as AI. For the count objectives, slow with the run's AI, not stuck. For the others, not established: needs the Unity run | Nothing in those score modes: a person flying the seat scores | Jackstraw and Corona in every setup of the first pass, Harvest and Shatterplane launched alone, Kelpwood twice; Rampage, Hijack, Bends, Scarab Scramble in every setup at the default budget |
| 4.2 a race restarted by the run | A flaw of this work's own run (the raised turn end), not of the game. FIXED | Nothing: only the headless run raised that event | Yes before the fix (Warpline, any setup, `--budget 90`); after it every replayed race finished by itself |
| 4.3 matches that play slowly | Not established: an Amoebius cost or a real load problem of those scenes. Needs a profile in Unity | Unknown | Tollway with six or seven seats and Wrecking Ball with three or four in a long match; Redline at intensity 3 with four seats |
| 4.4 a match shorter than a second | The run's own blind spot ("no AI vessel moved"). FIXED. The three-second match itself is a design question | Six Grizzlies at intensity 1 finish Grizzly Charge in two to four seconds | Yes: Grizzly Charge seed 20323215 |
| 4.5 errors a match logged | Game or engine-port code logging an error during the match; none changes what was shown, launched, seated or reported | Nothing visible in the run | Listed per card in 4.5 |

The harness's own limits are the ones named in section 4 (a seat the run flies does not score in a score race; a
race is left to finish by itself) and the values a stage does not state (`unread` in each record): the end screen
prints no AI level, and an unpicked arena AI draws no hull.

## 4. What the run saw of the matches themselves

None of this is a fidelity mismatch: in every setup named here, each stage that was read agrees with what the panel
showed. It is what a headless player sees of a match while it waits for the end screen.

### 4.1 Matches that do not end by themselves

The run hands the pilot's seat to the stock autopilot and waits for the game-over event. At the default budget (600
game seconds) 38 of the first pass's 210 matches and 25 of the wide set's 80 never fired it. Three kinds:

- **Five score modes** (Jackstraw, Corona, Kelpwood, Harvest, Shatterplane). Part of the cause is in the game's own
  code and is not a fault: the mode's own scoring pilot is armed only on seats that were CREATED as AI
  (`if (p == null || !p.IsInitializedAsAI) continue;` in `JackstrawHunter`, `CoronaStinger`, `KelpwoodHunter`,
  `HarvestReaper`, `ShatterplaneSquarer`), so the pilot's own seat does not play the mode while the run flies it. A
  card launched with the pilot alone (Harvest, Shatterplane) then has nobody who scores. A person at the controls
  scores.
- **Count objectives** (Larder's 16 missiles, Woodpecker's 150 prisms, Stingherd's 12 stings, Trawl's 300 prisms,
  Depth Charge's 1500, Pod Hunt's 15 blasts, Railrush's 20 hits, Landslide's 500, Sentry's 40 zaps, Blastline's and
  Riptide's 600). Slow with the run's AI, not stuck: the same cards ended once the random setup added AI or raised
  their level. Whether a person alone finishes a solo Trawl, Blastline, Riptide, Woodpecker or Depth Charge is not
  established by an AI-flown run.
- **The rest** (Rampage, Hijack, Bends and Scarab Scramble in every setup of the wide set; Lancefall twice). Not
  established: the seats the panel offers by default may not be able to end the mode, or it is an Amoebius artefact.
  It needs the Unity run.

Since `91abe0125e` the run gives the match its budget and then raises the game's own turn-end event
(`GameDataSO.InvokeGameTurnConditionsMet`, the call a turn monitor makes); the mode's own chain draws the end screen
and it is read and judged like any other (`Docs/LAUNCH/SMOKE_TEST.md`, "A match that does not end by itself"). The
whole-roster sweep used a budget of 90 game seconds to be fast, so 228 of its 264 matches that are not races were
ended this way (the other 36 ended by themselves inside the budget, and all 96 race matches finished by themselves:
4.2). That sweep therefore proves what the end screen reports; it does not say which matches end by themselves. The
plain smoke test's sixth check is the one that plays a match to its own end (`Tools/Launch/smoke_report.py`,
`Docs/LAUNCH/SMOKE_TEST.md`).

### 4.2 A race is never ended by the run (a flaw of this work, found by the sweep and fixed)

The end-of-match change first raised the turn end in every mode. A race is the exception: a gate race (23 cards) and
Skim Race end only when a racer reaches the objective (`GateRaceController.OnTurnEndedCustom` and
`SkimRaceController.OnTurnEndedCustom` return unless the scoring rule's `IsObjectiveReached` says so), and a turn
that ends with nobody finished sets up a new round. The raised turn end restarted the race. In the sweep's first
plays Warpline and Redline (four setups each) and one setup each of Burrow Run and Lantern Run never drew an end
screen: four turn ends were raised, the race began again each time, and it ran to 450 game seconds. Breakwater and
Headlong ended only after 290 to 448 game seconds. At the default budget the same races had finished by
themselves in 55 to 239 game seconds.

Fixed in `f1cb49f2b8`: the run raises nothing in a race (`RealPlayRun.EndsOnlyOnItsObjective` names the controllers;
each result says `endsOnItsObjective`) and a race keeps the config's full budget whatever the sweep's short budget is.
`check_arcade_contract.py` now fails a card whose controller gates its end on `IsObjectiveReached` and is not named
there, so a new race family cannot be missed. Played again on the fixed tree, on three machines: 84 race setups of 21
cards. Every one ended by itself with no turn end raised, after 33 to 239 game seconds. The other three race cards
(Skim Race, Slingshot, Thresher Time) had finished by themselves in the sweep, in 56 to 85 game seconds with nothing
raised.

### 4.3 Matches that play slowly on Amoebius

A few setups ran into the runner's own real-time limit with the match still running, or with the end screen up but
not yet read. No stage that was read disagreed in any of them.

- **Tollway and Wrecking Ball.** At the default budget (600 game seconds) all three setups of each stopped at a 900 s
  limit after only 59 to 212 game seconds: game time ran at 0.07 to 0.24 of real time, where the run asks for four
  times. In the sweep (budget 90) Tollway with two and with six seats and Wrecking Ball alone were read cleanly;
  Tollway with seven seats and Wrecking Ball with three and with four were not (30 to 73 game seconds reached). Played
  again with a 30-game-second match, all eight setups of the two cards were read and are clean (49 to 138 real seconds
  a setup, one to seven seats); their rows in the tables come from that play. The launch chain is faithful on these
  cards. What is slow is the match itself, with several seats, once it has run for a while.
- **Redline.** The race finishes by itself in 90 to 200 game seconds, but the scene it leaves is the largest seen:
  562,000 to 1,165,000 live behaviours with four seats, where the median of this machine's 120 sweep setups ended on
  84,000 (a setup took 80 real seconds at the median, three players at once). On the fixed tree its `default` took 150
  real seconds, `r1` (intensity 1, four seats) 204 and `r2` (intensity 3, four seats) 451. `remembered` (the same four
  seats) finished its race at 198 game seconds and drew the end screen, and the run had not read it when the 645 s
  limit stopped the player. Played a third time, by itself and with a limit of 1,800 s a setup, all four setups were
  read and are clean, in 134, 228, 373 and 626 real seconds (`remembered`: the race ended at 192 game seconds and the
  scene held 1,132,000 live behaviours); the card's rows in the tables come from that play.
- **Astro League, `remembered`.** In the sweep its end screen was not read inside the limit of that time (453 s).
  Played again by itself it was read and is clean after 428 real seconds, where `r2` with the same seats took 94. Each
  launch deals its two AI a hull again (3.2), so the two matches need not have flown the same vessels; whether that
  explains the time was not looked into.
- **Scene size alone does not explain it.** Bloomrush, Bends and Rampage end their 90 game seconds on 636,000 to
  726,000 live behaviours and took 102 to 186 real seconds a setup, while Tollway (122,000 to 166,000) and Wrecking
  Ball (102,000 to 127,000) with several seats are the ones that did not finish in 453. Scurry with four seats took
  334 and 339 real seconds (333,000 and 356,000).

Not established: whether this is a cost of Amoebius (its prism render service is off there, so every prism stays on
the legacy MeshRenderer path) or a real load problem of these scenes with several vessels. It needs a profile in
Unity. For the run it means: give a card like these a longer `--timeout`, or a shorter match (`--budget`).

### 4.4 A match shorter than a second

Grizzly Charge at intensity 1 ended after 24 game seconds with two seats, 12 to 18 with four and 2 to 4 with six. The
two six-seat setups were first written "no AI vessel moved": the run sampled positions every half real second, and
at time scale 4 that match is over in less than one. The run now samples when a turn begins and when the match ends
as well (`f1cb49f2b8`). Played again, both six-seat setups show six of six AI vessels moving. Whether a three-second
match is what six Grizzlies at intensity 1 should play is a question for the mode's owner (the Grizzly lane,
jtgjones), asked here and not answered.

### 4.5 Errors a match logged

Listed under the tables; they do not change the verdict.

| What was logged | Where | Seen in | What is known |
|---|---|---|---|
| The error "Projectile already released! Should not call twice!" | `ProjectilePoolManager.Release` (line 20): the guard that refuses to release one projectile to its pool a second time | Breakwater (3 of 4 setups, in the sweep and again in the replay), Salvo (`default`: five times; `r2`, seed 20305215: once), Regatta (`r1` and `remembered` of the replay, once each; in none of the sweep's four plays) | The guard works, so nothing is lost; the caller that releases twice was not looked for. The bug ledger files this message as a real game error, not as noise (`BugLedgerNoiseTests.AGameError_IsStillFiled`) |
| `NullReferenceException` in `GrizzlyRushActionExecutor.CancelToken` (line 256), called from `HandleTurnEnd` (line 247); then the turn monitor's "A turn-end subscriber THREW ... later subscribers never ran" | When the race ends | Grizzly Time, all four setups, in every play of the card | By reading: `CancelToken(ref cts)` calls `cts.Cancel()` and then `cts.Dispose()` on the field itself. On Amoebius the cancelled task's `finally` runs inside `Cancel()` and sets that field to null, so `Dispose()` is called on null. In Unity a UniTask continuation normally runs on a later tick, so this is probably an Amoebius-only fault; not confirmed. The end screen was still drawn and agrees in all four. The file is in the Grizzly lane (jtgjones, in flight): reported, not edited |
| `NullReferenceException` in `GenericPoolManager.CreateInstance` (line 329), from `Prewarm` in `Awake`, on "[SkyburstMissile Projectile Factory]" | Right after Play Again reloaded the scene | Breakwater `default`, twice in the sweep's first play; not in the replay | Seen in one play; not traced |

These need a Unity run before anyone acts on them: Amoebius loads scenes and prefabs with its own code.

## 5. What this does not prove

- **Unity.** Amoebius compiles the same game scripts, but loads scenes and prefabs, draws uGUI and runs Netcode with
  its own code. A mismatch it shows is in the game's logic and worth a look; a pass is not a Unity pass.
- **A party.** One host, offline. A guest's panel, a second human's seat and the replicated roster are not exercised
  here (the launch matrix drives guests and squads on the host's panel; a second machine is covered by nothing yet).
- **What was not played:** the Maelstrom hub, the weekly challenge, Switchback's seed picker, the arena's
  vessel-selection modes other than "choose", the crew seats. The launch matrix covers the weekly challenge, the
  Maelstrom's rounds and the arena's hull modes without a scene.
- **Random presses are a sample.** Two seeds a card. A pass says those presses were faithful; a failure is replayed
  from its seed. The matrix runs 12 random setups a card in about a quarter of a second a card; real play is the slow
  proof that the scene, the spawner's own loop and the scoreboard agree with it.
- **Pixels.** The run reads the panel's widgets, the seats in the scene and the scoreboard's text, not a screenshot.
- **The level an AI flies LIKE.** The run compares the level a seat was stamped with, not its flying.
- **Whether a match ends by itself** when the sweep uses a short budget (section 4).
- **Two runs on one machine sharing a control port** fail both; the runner now refuses to start on a port in use.

## 6. Run it

Without Unity (needs the .NET 10 SDK; `Docs/claude/TESTING_AND_CI.md`):

```
# every card, the fast sweep: built, played and judged (about 200 minutes for 90 cards on one 4-core machine;
# --share 1/3, 2/3 and 3/3 on three machines: about an hour each)
python3 Tools/Build/arcade_fidelity.py --only realplay --realplay full --match-seconds 90

# one new card, all three layers
python3 Tools/Build/arcade_fidelity.py --card <Mode> --realplay

# the pieces: build the player, play, judge; --setups lists what each panel showed
dotnet build Port/src/CosmicShore.Player
python3 Tools/Launch/realplay_amoebius.py --set full --budget 90 --jobs 3 --out Logs/ModeFidelityAmoebius
python3 Tools/Launch/smoke_report.py fidelity Logs/ModeFidelityAmoebius --markdown --setups
```

In Unity, close the editor (one Unity per project), then from the checkout:

```
# quick: 6 cards x (default + 1 random)
Unity -batchmode -projectPath . -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run -smokeFidelity quick -smokeOut Logs/ModeFidelity -smokeQuit -logFile -

# full: every rostered card x (default + 2 random + remembered)
Unity -batchmode -projectPath . -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run -smokeFidelity full -smokeOut Logs/ModeFidelity -smokeQuit -logFile -

python3 Tools/Launch/smoke_report.py fidelity Logs/ModeFidelity
```

Or in the open editor: `FrogletTools > Build > Mode Smoke Test > Run Fidelity Quick Set` / `Run Fidelity Every Card`.

## 7. Where it is

| What | Where |
|---|---|
| The run (play loop, probe, panel presses, verdict, console command) | `Assets/_Scripts/System/RealPlayFidelity/` |
| The Unity runner's fidelity branch | `Assets/_Scripts/Editor/Launch/ModeSmokeDriver.cs`, `ModeSmokeLauncher.cs`, `ModeSmokeReport.cs` |
| Config (quick cards, random setups, base seed, presses, match budget, ending a match at the budget) | `Assets/_SO_Assets/Launch/ModeSmokeConfig.asset` (`ModeSmokeConfigSO`) |
| Report tool and its negative controls | `Tools/Launch/smoke_report.py` (`fidelity`, `--setups`, `self-test`) |
| The Amoebius runner | `Tools/Launch/realplay_amoebius.py` |
| The one command over all three layers | `Tools/Build/arcade_fidelity.py` |
| Verdict tests | `Assets/_Scripts/Tests/Editor/RealPlayCompareTests.cs`, `RealPlaySmokeEntryTests.cs` |
| The fix (3.1) | `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.RememberedSetup.cs` (`RestoreRememberedRoster`) |
| Which modes the run never ends (races), and the check that keeps that list honest | `RealPlayRun.EndsOnlyOnItsObjective`; `Tools/Build/check_arcade_contract.py`, rule `turns` |
| How it works, what it checks and does not | `Docs/LAUNCH/SMOKE_TEST.md` |
| The Unity run still owed | `Docs/UNITY_VERIFICATION_CHECKLIST.md`, 2026-12-13 "Arcade real-play fidelity" |

## Appendix: what each card's panel showed

One row a card. Each cell is what the launch panel showed when Start was pressed (teams in the order the lineup drew
them; "you" is the pilot's own seat), with the number of presses that led to it. The fourth setup opens the card
again after `r2` and must show `r2`'s intensity, seat count and own team. "The four matches ended" says how: by
itself, or by the run at the budget (section 4). "all agree" means: in all four setups the launch data, the seats in
the game scene and the end screen agree with what the panel showed, Play Again seated the same match, and the
re-opened card kept the last launch. The seeds of `r1` and `r2` are derived from the base seed
20261213 and the card's mode id; `smoke_report.py fidelity <dir> --setups` prints each one.

| Card | default (nothing pressed) | r1 (seeded random presses) | r2 (seeded random presses) | The four matches ended | Every stage |
|---|---|---|---|---|---|
| AstroLeague | I2, 2 seats: Jade (you Squirrel); Ruby (AI Medium (no hull shown)) (1 presses) | I2, 3 seats: Jade (you Squirrel, AI Easy (no hull shown)); Ruby (AI Medium (no hull shown)) (12 presses) | I2, 3 seats: Jade (you Squirrel, AI Hard (no hull shown)); Ruby (AI Hard (no hull shown)) (9 presses) | 4 by the run | default: Play Again dealt an unpicked AI another hull (3.2) |
| Bends | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 2 seats: Jade (you); Ruby (AI Legendary) (10 presses) | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) (7 presses) | 4 by the run | all agree |
| Blastline | I1, 1 seat: Jade (you) | I1, 1 seat: Jade (you) (8 presses) | I1, 3 seats: Jade (you); Ruby (AI Medium); Gold (AI Hard) (8 presses) | 4 by the run | all agree |
| Bloomrush | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 2 seats: Gold (you); Jade (AI Hard) (6 presses) | I1, 3 seats: Jade (you); Gold (AI Hard); Ruby (AI Easy) (9 presses) | 4 by the run | all agree |
| Breach | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 3 seats: Jade (you, AI Hard); Ruby (AI Easy) (7 presses) | I2, 2 seats: Ruby (you, AI Hard) (7 presses) | 4 by itself | all agree |
| Breakwater | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 3 seats: Jade (you); Ruby (AI Medium, AI Medium) (6 presses) | I1, 2 seats: Jade (you, AI Easy) (9 presses) | 4 by itself | all agree |
| BrittleStarTime | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 4 seats: Jade (you, AI Easy); Ruby (AI Medium); Gold (AI Easy) (8 presses) | I4, 4 seats: Ruby (you, AI Easy); Jade (AI Easy); Gold (AI Easy) (8 presses) | 4 by itself | all agree |
| Broadside | I2, 2 seats: Jade (you Scarab); Ruby (AI Medium (no hull shown)) (1 presses) | I2, 4 seats: Gold (you Scarab, AI Medium (no hull shown)); Ruby (AI Hard (no hull shown)); Jade (AI Medium (no hull shown)) (8 presses) | I2, 4 seats: Ruby (you Meerkat, AI Medium (no hull shown)); Jade (AI Medium (no hull shown), AI Medium (no hull shown)) (11 presses) | 1 by itself, 3 by the run | default: Play Again dealt an unpicked AI another hull (3.2) |
| BroodRush | I2, 2 seats: Jade (you Squirrel); Ruby (AI Medium (no hull shown)) (1 presses) | I2, 2 seats: Gold (you Squirrel); Jade (AI Medium Meerkat) (11 presses) | I2, 2 seats: Jade (you Squirrel, AI Medium (no hull shown)) (12 presses) | 4 by the run | default: Play Again dealt an unpicked AI another hull (3.2) |
| Bullrush | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 3 seats: Jade (you); Gold (AI Medium); Ruby (AI Medium) (7 presses) | I3, 5 seats: Jade (you); Gold (AI Easy, AI Medium); Ruby (AI Medium, AI Medium) (8 presses) | 2 by itself, 2 by the run | all agree |
| BurrowRun | I1, 1 seat: Jade (you) | I2, 1 seat: Jade (you) (7 presses) | I3, 2 seats: Jade (you); Gold (AI Medium) (8 presses) | 4 by itself | all agree |
| CaveIn | I1, 1 seat: Jade (you) | I4, 3 seats: Jade (you, AI Medium); Ruby (AI Easy) (8 presses) | I2, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) (8 presses) | 2 by itself, 2 by the run | all agree |
| Chum | I1, 1 seat: Jade (you) | I1, 3 seats: Jade (you); Gold (AI Easy, AI Easy) (8 presses) | I2, 1 seat: Jade (you) (8 presses) | 4 by the run | all agree |
| CleanerRam | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 3 seats: Jade (you, AI Medium); Ruby (AI Easy) (9 presses) | I3, 4 seats: Jade (you, AI Hard); Ruby (AI Legendary); Gold (AI Hard) (8 presses) | 3 by itself, 1 by the run | all agree |
| Cleave | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | I4, 4 seats: Gold (you); Jade (AI Medium, AI Medium); Ruby (AI Medium) (7 presses) | I4, 4 seats: Ruby (you, AI Medium); Jade (AI Hard, AI Hard) (9 presses) | 4 by the run | all agree |
| Corona | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 3 seats: Gold (you, AI Easy); Jade (AI Easy) (8 presses) | I1, 4 seats: Ruby (you, AI Easy); Jade (AI Easy); Gold (AI Easy) (8 presses) | 4 by the run | all agree |
| DecoyRun | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 4 seats: Jade (you, AI Medium); Ruby (AI Hard); Gold (AI Medium) (8 presses) | I4, 3 seats: Jade (you); Gold (AI Medium, AI Medium) (9 presses) | 4 by itself | all agree |
| DenBuilder | I1, 1 seat: Jade (you) | I2, 2 seats: Gold (you); Ruby (AI Medium) (8 presses) | I2, 5 seats: Gold (you); Ruby (AI Easy, AI Easy); Jade (AI Easy, AI Easy) (8 presses) | 4 by the run | all agree |
| DepthCharge | I1, 1 seat: Jade (you) | I1, 3 seats: Jade (you); Ruby (AI Legendary); Gold (AI Legendary) (6 presses) | I2, 4 seats: Jade (you, AI Legendary); Ruby (AI Legendary); Gold (AI Legendary) (8 presses) | 4 by the run | all agree |
| DogFight | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 4 seats: Jade (you, AI Legendary); Ruby (AI Medium, AI Medium) (9 presses) | I3, 5 seats: Jade (you, AI Legendary); Ruby (AI Hard, AI Legendary); Gold (AI Medium) (10 presses) | 4 by itself | all agree |
| Dustup | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Jade (you); Ruby (AI Medium, AI Medium) (7 presses) | I4, 3 seats: Jade (you); Ruby (AI Medium); Gold (AI Hard) (8 presses) | 4 by the run | all agree |
| Flatline | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Gold (you); Ruby (AI Medium); Jade (AI Easy) (9 presses) | I4, 6 seats: Ruby (you, AI Easy, AI Easy); Jade (AI Legendary); Gold (AI Easy, AI Easy) (7 presses) | 4 by the run | all agree |
| Flitstrike | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 3 seats: Jade (you); Ruby (AI Medium); Gold (AI Medium) (7 presses) | I2, 4 seats: Jade (you); Ruby (AI Legendary, AI Medium); Gold (AI Medium) (7 presses) | 1 by itself, 3 by the run | all agree |
| Glasshouse | I1, 1 seat: Jade (you) | I1, 4 seats: Jade (you, AI Hard); Ruby (AI Hard); Gold (AI Medium) (8 presses) | I3, 6 seats: Gold (you, AI Easy, AI Easy); Ruby (AI Easy); Jade (AI Easy, AI Easy) (6 presses) | 4 by the run | all agree |
| Gorge | I1, 1 seat: Jade (you) | I4, 2 seats: Jade (you); Gold (AI Hard) (7 presses) | I4, 4 seats: Jade (you); Gold (AI Medium, AI Medium); Ruby (AI Medium) (8 presses) | 4 by the run | all agree |
| GrizzlyCharge | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 4 seats: Jade (you, AI Medium, AI Easy); Ruby (AI Medium) (10 presses) | I1, 6 seats: Jade (you, AI Medium); Ruby (AI Medium, AI Medium); Gold (AI Medium, AI Medium) (7 presses) | 4 by itself | all agree |
| GrizzlyTime | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 4 seats: Jade (you); Ruby (AI Medium); Gold (AI Medium, AI Medium) (8 presses) | I3, 3 seats: Jade (you); Ruby (AI Legendary, AI Legendary) (9 presses) | 4 by itself | all agree |
| Harvest | I1, 1 seat: Jade (you) | I1, 4 seats: Jade (you, AI Medium, AI Medium); Ruby (AI Medium) (8 presses) | I3, 5 seats: Jade (you, AI Hard, AI Hard); Ruby (AI Hard, AI Hard) (8 presses) | 4 by the run | all agree |
| Haul | I1, 1 seat: Jade (you) | I3, 3 seats: Jade (you, AI Hard, AI Hard) (8 presses) | I4, 5 seats: Gold (you); Jade (AI Hard, AI Easy, AI Hard); Ruby (AI Hard) (7 presses) | 4 by the run | all agree |
| Headlong | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 2 seats: Jade (you); Ruby (AI Medium) (7 presses) | I3, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) (7 presses) | 4 by itself | all agree |
| Hedgerow | I1, 1 seat: Jade (you) | I4, 3 seats: Jade (you); Ruby (AI Legendary); Gold (AI Legendary) (6 presses) | I4, 7 seats: Jade (you, AI Legendary); Ruby (AI Legendary, AI Legendary, AI Legendary); Gold (AI Hard, AI Legendary) (8 presses) | 4 by the run | all agree |
| Hijack | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 2 seats: Ruby (you); Jade (AI Medium) (7 presses) | I3, 4 seats: Ruby (you); Jade (AI Easy, AI Medium); Gold (AI Medium) (9 presses) | 4 by the run | all agree |
| Honeycomb | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 3 seats: Jade (you); Ruby (AI Medium); Gold (AI Medium) (9 presses) | I4, 3 seats: Jade (you, AI Easy); Ruby (AI Legendary) (9 presses) | 4 by the run | all agree |
| IceShelf | I1, 1 seat: Jade (you) | I1, 4 seats: Jade (you, AI Medium, AI Medium); Ruby (AI Easy) (9 presses) | I3, 3 seats: Jade (you, AI Medium); Ruby (AI Medium) (7 presses) | 4 by the run | all agree |
| Jackstraw | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 2 seats: Ruby (you); Gold (AI Medium) (7 presses) | I1, 3 seats: Gold (you, AI Medium); Jade (AI Medium) (6 presses) | 4 by the run | all agree |
| Joust | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 4 seats: Jade (you); Gold (AI Easy, AI Easy, AI Easy) (8 presses) | I4, 4 seats: Ruby (you); Gold (AI Easy, AI Easy, AI Easy) (8 presses) | 4 by the run | all agree |
| Kelpwood | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 2 seats: Jade (you); Gold (AI Medium) (6 presses) | I3, 4 seats: Jade (you); Gold (AI Easy); Ruby (AI Medium, AI Medium) (10 presses) | 2 by itself, 2 by the run | all agree |
| Lancefall | I1, 1 seat: Jade (you) | I4, 2 seats: Jade (you); Ruby (AI Medium) (7 presses) | I4, 4 seats: Jade (you); Ruby (AI Legendary); Gold (AI Legendary, AI Legendary) (9 presses) | 4 by the run | all agree |
| Landslide | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 2 seats: Gold (you); Jade (AI Hard) (7 presses) | I1, 4 seats: Gold (you, AI Legendary, AI Hard); Ruby (AI Easy) (9 presses) | 4 by the run | all agree |
| LanternRun | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 2 seats: Ruby (you); Gold (AI Legendary) (7 presses) | I1, 6 seats: Ruby (you); Gold (AI Medium, AI Medium); Jade (AI Medium, AI Medium, AI Medium) (7 presses) | 4 by itself | all agree |
| Larder | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Jade (you, AI Hard); Gold (AI Hard) (10 presses) | I1, 4 seats: Jade (you, AI Hard); Gold (AI Medium); Ruby (AI Legendary) (11 presses) | 4 by the run | all agree |
| Longshot | I1, 1 seat: Jade (you) | I1, 2 seats: Jade (you); Ruby (AI Medium) (9 presses) | I1, 3 seats: Jade (you); Ruby (AI Hard, AI Medium) (9 presses) | 4 by the run | all agree |
| Marionette | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Legendary); Gold (AI Medium) (7 presses) | I2, 6 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Hard, AI Medium, AI Medium) (8 presses) | 3 by itself, 1 by the run | all agree |
| Palisade | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | I4, 4 seats: Gold (you, AI Legendary); Jade (AI Medium); Ruby (AI Legendary) (9 presses) | I2, 4 seats: Gold (you, AI Hard, AI Hard); Jade (AI Hard) (8 presses) | 4 by the run | all agree |
| PerchRun | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 3 seats: Jade (you); Ruby (AI Easy); Gold (AI Medium) (9 presses) | I2, 3 seats: Jade (you, AI Medium, AI Medium) (10 presses) | 4 by itself | all agree |
| PodHunt | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 4 seats: Ruby (you); Jade (AI Medium, AI Medium); Gold (AI Medium) (6 presses) | I4, 5 seats: Ruby (you); Jade (AI Medium, AI Medium, AI Medium); Gold (AI Medium) (10 presses) | 4 by the run | all agree |
| Railrush | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 4 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Medium) (8 presses) | I4, 6 seats: Jade (you, AI Medium, AI Medium); Ruby (AI Medium, AI Medium, AI Medium) (7 presses) | 4 by the run | all agree |
| Rampage | I1, 1 seat: Jade (you) | I3, 3 seats: Jade (you, AI Hard); Ruby (AI Hard) (7 presses) | I1, 3 seats: Jade (you, AI Hard, AI Hard) (7 presses) | 4 by the run | all agree |
| Redline | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 4 seats: Jade (you, AI Medium, AI Medium); Gold (AI Medium) (6 presses) | I3, 4 seats: Jade (you, AI Easy); Gold (AI Easy); Ruby (AI Medium) (9 presses) | 4 by itself | all agree |
| Reefbuild | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 3 seats: Gold (you); Jade (AI Medium, AI Medium) (9 presses) | I4, 4 seats: Ruby (you, AI Legendary); Jade (AI Legendary, AI Legendary) (6 presses) | 4 by the run | all agree |
| Regatta | I2, 2 seats: Jade (you Squirrel); Ruby (AI Medium (no hull shown)) (1 presses) | I2, 5 seats: Jade (you Swordfish); Ruby (AI Hard (no hull shown), AI Medium (no hull shown), AI Medium (no hull shown), AI Medium (no hull shown)) (11 presses) | I2, 7 seats: Jade (you Swordfish); Ruby (AI Hard (no hull shown), AI Hard (no hull shown), AI Hard (no hull shown), AI Hard (no hull shown), AI Hard (no hull shown)); Gold (AI Hard (no hull shown)) (9 presses) | 4 by itself | default: Play Again dealt an unpicked AI another hull (3.2) |
| Riposte | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | I1, 2 seats: Jade (you); Ruby (AI Medium) (6 presses) | I2, 2 seats: Jade (you); Ruby (AI Medium) (8 presses) | 1 by itself, 3 by the run | all agree |
| Riptide | I1, 1 seat: Jade (you) | I1, 3 seats: Ruby (you, AI Medium); Gold (AI Legendary) (8 presses) | I1, 5 seats: Ruby (you); Gold (AI Hard, AI Hard, AI Hard); Jade (AI Hard) (8 presses) | 4 by the run | all agree |
| Salvo | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Jade (you, AI Hard, AI Medium) (9 presses) | I4, 6 seats: Jade (you, AI Medium, AI Medium, AI Medium); Ruby (AI Medium, AI Medium) (7 presses) | 1 by itself, 3 by the run | all agree |
| ScarabRally | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 4 seats: Jade (you, AI Hard); Ruby (AI Medium, AI Hard) (8 presses) | I2, 5 seats: Jade (you, AI Medium); Gold (AI Medium); Ruby (AI Medium, AI Medium) (8 presses) | 4 by itself | all agree |
| ScarabScramble | I1, 1 seat: Jade (you) | I2, 1 seat: Ruby (you) (8 presses) | I2, 2 seats: Gold (you); Ruby (AI Hard) (8 presses) | 4 by the run | all agree |
| Scurry | I1, 1 seat: Jade (you) | I2, 1 seat: Gold (you) (6 presses) | I2, 4 seats: Gold (you Squirrel); Jade (AI Easy (no hull shown), AI Easy (no hull shown)); Ruby (AI Easy (no hull shown)) (8 presses) | 4 by the run | all agree |
| Sentry | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 3 seats: Gold (you, AI Medium); Jade (AI Medium) (7 presses) | I2, 3 seats: Jade (you); Gold (AI Legendary, AI Easy) (9 presses) | 4 by the run | all agree |
| SerpentHood | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 2 seats: Jade (you); Ruby (AI Medium) (9 presses) | I2, 2 seats: Jade (you); Gold (AI Easy) (8 presses) | 1 by itself, 3 by the run | all agree |
| SerpentTime | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Ruby (you); Jade (AI Hard); Gold (AI Medium) (9 presses) | I1, 2 seats: Gold (you); Ruby (AI Medium) (8 presses) | 4 by itself | all agree |
| Shatterplane | I1, 1 seat: Jade (you) | I3, 3 seats: Jade (you); Ruby (AI Easy); Gold (AI Medium) (8 presses) | I2, 5 seats: Jade (you); Ruby (AI Legendary, AI Legendary); Gold (AI Legendary, AI Legendary) (8 presses) | 1 by itself, 3 by the run | all agree |
| Shockfront | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Jade (you); Ruby (AI Hard, AI Medium) (7 presses) | I1, 4 seats: Jade (you, AI Easy); Ruby (AI Easy); Gold (AI Easy) (8 presses) | 1 by itself, 3 by the run | all agree |
| Sirocco | I1, 1 seat: Jade (you) | I4, 3 seats: Jade (you); Ruby (AI Medium); Gold (AI Medium) (7 presses) | I4, 4 seats: Gold (you, AI Medium); Ruby (AI Legendary, AI Medium) (8 presses) | 4 by itself | all agree |
| Skein | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 2 seats: Ruby (you); Jade (AI Medium) (9 presses) | I1, 5 seats: Ruby (you); Gold (AI Medium, AI Medium); Jade (AI Medium, AI Medium) (7 presses) | 4 by itself | all agree |
| SkimRace | I1, 1 seat: Jade (you) | I1, 2 seats: Jade (you); Gold (AI Legendary) (8 presses) | I2, 4 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Medium) (7 presses) | 4 by itself | all agree |
| Slingshot | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 5 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Medium, AI Medium) (7 presses) | I4, 5 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium, AI Medium) (8 presses) | 4 by itself | all agree |
| SlipLine | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 5 seats: Jade (you); Ruby (AI Hard, AI Hard, AI Hard); Gold (AI Hard) (6 presses) | I2, 6 seats: Jade (you, AI Legendary); Ruby (AI Hard, AI Medium); Gold (AI Hard, AI Hard) (9 presses) | 4 by itself | all agree |
| Snap | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Jade (you); Gold (AI Medium, AI Legendary) (9 presses) | I4, 6 seats: Jade (you, AI Legendary); Gold (AI Easy, AI Legendary); Ruby (AI Legendary, AI Legendary) (7 presses) | 1 by itself, 3 by the run | all agree |
| Spearline | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | I3, 4 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Medium) (7 presses) | I2, 4 seats: Jade (you, AI Easy); Ruby (AI Easy); Gold (AI Easy) (7 presses) | 4 by itself | all agree |
| Standoff | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 3 seats: Jade (you, AI Medium); Ruby (AI Easy) (9 presses) | I1, 4 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Easy) (9 presses) | 4 by itself | all agree |
| Starweave | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 4 seats: Jade (you, AI Easy); Ruby (AI Easy); Gold (AI Easy) (8 presses) | I3, 2 seats: Ruby (you); Gold (AI Legendary) (9 presses) | 4 by the run | all agree |
| Stingherd | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 4 seats: Jade (you, AI Hard, AI Hard); Ruby (AI Hard) (10 presses) | I3, 5 seats: Jade (you, AI Legendary); Ruby (AI Legendary, AI Legendary); Gold (AI Legendary) (7 presses) | 4 by the run | all agree |
| Switchback | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 2 seats: Jade (you, AI Medium) (6 presses) | I2, 4 seats: Jade (you); Gold (AI Medium, AI Hard); Ruby (AI Medium) (9 presses) | 4 by itself | all agree |
| Tapestry | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 4 seats: Jade (you, AI Easy); Ruby (AI Easy); Gold (AI Easy) (8 presses) | I4, 4 seats: Ruby (you); Jade (AI Legendary, AI Legendary); Gold (AI Legendary) (9 presses) | 4 by the run | all agree |
| Thornbush | I1, 1 seat: Jade (you) | I1, 2 seats: Jade (you); Gold (AI Medium) (7 presses) | I1, 3 seats: Gold (you, AI Medium); Jade (AI Hard) (7 presses) | 4 by the run | all agree |
| Thornline | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 2 seats: Jade (you, AI Medium) (7 presses) | I3, 3 seats: Jade (you, AI Hard); Gold (AI Medium) (10 presses) | 4 by itself | all agree |
| ThresherTime | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 2 seats: Jade (you); Gold (AI Legendary) (8 presses) | I2, 3 seats: Jade (you, AI Legendary); Ruby (AI Easy) (8 presses) | 4 by itself | all agree |
| Tollway | I1, 2 seats: Jade (you); Ruby (AI Medium) | I2, 6 seats: Gold (you, AI Medium); Jade (AI Medium, AI Medium, AI Medium); Ruby (AI Medium) (6 presses) | I3, 7 seats: Gold (you, AI Legendary, AI Legendary); Jade (AI Legendary, AI Legendary, AI Legendary); Ruby (AI Legendary) (9 presses) | 4 by the run | all agree |
| Trawl | I1, 1 seat: Jade (you) | I1, 1 seat: Gold (you) (6 presses) | I4, 4 seats: Gold (you, AI Hard); Jade (AI Hard, AI Hard) (7 presses) | 4 by the run | all agree |
| Treeline | I1, 1 seat: Jade (you) | I1, 2 seats: Jade (you); Ruby (AI Medium) (7 presses) | I4, 2 seats: Jade (you); Ruby (AI Medium) (8 presses) | 4 by the run | all agree |
| Undermine | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 2 seats: Jade (you); Ruby (AI Easy) (8 presses) | I4, 5 seats: Gold (you, AI Easy, AI Easy); Jade (AI Easy, AI Easy) (8 presses) | 4 by the run | all agree |
| Undertow | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 2 seats: Jade (you); Ruby (AI Easy) (6 presses) | I4, 4 seats: Jade (you, AI Easy); Gold (AI Hard, AI Easy) (8 presses) | 4 by the run | all agree |
| Warpline | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 1 seat: Jade (you) (6 presses) | I3, 1 seat: Jade (you) (6 presses) | 4 by itself | all agree |
| Warren | I1, 2 seats: Jade (you); Ruby (AI Medium) | I3, 3 seats: Gold (you); Jade (AI Medium); Ruby (AI Easy) (9 presses) | I4, 4 seats: Ruby (you); Jade (AI Medium, AI Medium, AI Medium) (7 presses) | 4 by the run | all agree |
| Waystation | I1, 2 seats: Jade (you); Ruby (AI Medium) | I4, 3 seats: Jade (you); Ruby (AI Hard); Gold (AI Medium) (8 presses) | I4, 6 seats: Jade (you, AI Medium); Ruby (AI Medium, AI Medium); Gold (AI Medium, AI Medium) (6 presses) | 4 by itself | all agree |
| WildlifeLiberation | I1, 1 seat: Jade (you) | I3, 3 seats: Jade (you, AI Legendary, AI Medium) (8 presses) | I1, 8 seats: Jade (you, AI Medium, AI Medium, AI Medium, AI Medium, AI Medium); Gold (AI Medium); Ruby (AI Medium) (6 presses) | 4 by the run | all agree |
| Windrow | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Jade (you); Gold (AI Legendary); Ruby (AI Legendary) (9 presses) | I4, 4 seats: Jade (you); Gold (AI Legendary); Ruby (AI Legendary, AI Legendary) (6 presses) | 4 by the run | all agree |
| Woodpecker | I1, 1 seat: Jade (you) | I1, 4 seats: Jade (you, AI Legendary); Ruby (AI Legendary); Gold (AI Legendary) (8 presses) | I3, 6 seats: Jade (you, AI Legendary); Ruby (AI Legendary, AI Legendary); Gold (AI Legendary, AI Legendary) (6 presses) | 4 by the run | all agree |
| WrasseRun | I1, 2 seats: Jade (you); Ruby (AI Medium) | I1, 3 seats: Jade (you, AI Medium); Gold (AI Medium) (9 presses) | I4, 4 seats: Jade (you, AI Medium); Gold (AI Hard, AI Legendary) (10 presses) | 4 by itself | all agree |
| WreckingBall | I1, 1 seat: Jade (you) | I1, 3 seats: Ruby (you); Jade (AI Medium, AI Medium) (6 presses) | I4, 4 seats: Ruby (you); Jade (AI Medium); Gold (AI Medium, AI Medium) (6 presses) | 4 by the run | all agree |
