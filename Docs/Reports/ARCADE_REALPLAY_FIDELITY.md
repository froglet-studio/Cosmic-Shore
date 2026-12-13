# Arcade real-play fidelity: what the launch panel shows against what plays (2026-12-13)

For Yash, who asked: "whatever is there in the config panel should come in the game. I should not see after the game
ends that I chose one gold, one jade, one ruby, and here it shows I had a teammate of gold and one ruby. I chose no
intensity, it defaulted to 4, I saw it in the UI, but when I'm playing it's intensity 1."

Branch `claude/arcade-fidelity-s3-realplay` (not merged, no pull request). How the run works and how to run it:
`Docs/LAUNCH/SMOKE_TEST.md`, "The fidelity run". This file is the results.

## 1. In one minute

- **Built:** a fidelity run inside the mode smoke test. Each card is launched from its REAL launch panel, several
  times (default, seeded-random presses, the remembered setup), and four stages are recorded with the same fields:
  what the panel SHOWED at Start, what was LAUNCHED (`GameDataSO`), what the match SEATED, what the end screen
  REPORTED. Any difference from shown fails the setup and names card, setup, seed, stage, field and both values.
- **Really played, on Amoebius** (the game's own `Assets/_Scripts` on Froglet's engine, headless, offline; no Unity in
  that session): the quick set (6 cards x 2 setups, 7 minutes),
  then a wide set of **20 cards x 4 setups = 80 setups** in 88 minutes (30 cards were planned; it was cut at 20 for
  time), with 336 presses on the panels' own buttons across intensities 1 to 4, 1 to 8 seats, all three teams and
  all four AI levels; then Skim Race and Regatta again on the pushed head. **In all 80 setups shown, launched and
  seated were read and agree. 55 reached the end screen, and reported agrees in all 55.** The other 25 did not
  finish their match on Amoebius, so there was no end screen to read.
- **Not played in Unity.** The Unity side (the same runtime code, ticked by `ModeSmokeLauncher`) passes the reference
  compile for the player, development-player and editor configurations and its verdict has EditMode tests; nobody has
  entered Play with it. First entry of the 2026-12-13 section in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
- **What it found:** in every setup that reached the end screen, **shown = launched = seated = reported**: the
  intensity, every seat's team, every AI's level and every hull the panel drew were the ones the match seated and the
  scoreboard printed. Neither of the two cases quoted above reproduced on the bleeding-edge of 2026-12-13
  (`e37dab50`, which already holds #2877 "default AI seats follow the humans" and the launch-roster-as-shown work).
  It did find four things next to them (section 3): one is fixed here, three are decisions for their owners.

## 2. What was run, and what was only compiled

| | Where | What | Result |
|---|---|---|---|
| Quick set | Amoebius, 3 players at once | 6 cards x (default + 1 random) = 12 setups, 436 s wall | 11 clean, 1 finding (Regatta: the rematch) |
| Wide set | Amoebius, 3 players at once | 20 cards x (default + 2 random + remembered) = 80 setups, 88 minutes wall (30 planned, cut at 20 for time) | 80 of 80: shown = launched = seated. 55 of 55 that reached the end screen: = reported. 2 rematch findings, 1 remembered finding. 25 matches did not finish |
| The pushed head | Amoebius | Skim Race and Regatta x 4 setups | Skim Race 4 of 4 clean (the fix holds); Regatta shows the rematch finding again |
| Whole roster (91 cards x 4 setups) | not run | about six hours at the measured rate on that machine; stopped twice early while the probe was being corrected | - |
| Unity editor / batchmode | not run | no Unity in the session | reference compile only (player, player-dev, editor: no errors in project code) |
| `smoke_report.py self-test` | local | a faithful setup passes; 10 unfaithful ones fail and name their field; a setup never read or never run fails | pass |
| `RealPlayCompareTests` (9 tests: the verdict, with the reported cases as negative controls) | no-Unity runner (`Tools/Build/prisma_edit_mode_tests/run.sh`, Amoebius's engine) | `DOTNET10_ROOT=$HOME/.dotnet10 bash Tools/Build/prisma_edit_mode_tests/run.sh Assets/_Scripts/Tests/Editor/RealPlayCompareTests.cs` | 9 passed, 0 failed. Not yet run in the Unity Test Runner |
| `RealPlaySmokeEntryTests` (3 tests: the eighth check on `ModeSmokeResult`) | not run | needs `CosmicShore.Editor`, so the Unity Test Runner | compiled only |
| `realplay_amoebius.py self-test` | local | a clean Amoebius entry is written `passed`, spoiled ones `failed` | pass |

The quick set ran on the commit before the remembered-roster fix; the wide set on the fix (the binary differs from
the pushed head only by a verbatim move of four methods into `ArcadeGameConfigureModal.RememberedSetup.cs`, which was
then built on Amoebius: it compiles).

### The wide set, card by card

| Card | Setups | Clean | Mismatches by field |
|---|---|---|---|
| SkimRace | 4 | 4 | - |
| Regatta | 4 | 3 | rematch.ai{domain,level,hull} x1 |
| Joust | 4 | 4 | - |
| Switchback | 4 | 4 | - |
| BroodRush | 4 | 3 | rematch.ai{domain,level,hull} x1 |
| Bloomrush | 4 | 4 | - |
| Broadside | 4 | 3 | - |
| AstroLeague | 4 | 1 | - |
| Riposte | 4 | 4 | - |
| Cleave | 4 | 4 | - |
| Scurry | 4 | 1 | - |
| DogFight | 4 | 2 | - |
| WildlifeLiberation | 4 | 1 | - |
| Rampage | 4 | 0 | - |
| Salvo | 4 | 0 | - |
| Hijack | 4 | 0 | - |
| Bends | 4 | 0 | - |
| ScarabScramble | 4 | 0 | remembered.humans[].domain x1 |
| Headlong | 4 | 4 | - |
| Waystation | 4 | 4 | - |

| Card | Setup | Seed | Stage | Field | Shown | Actual |
|---|---|---|---|---|---|---|
| Regatta | default | 0 | rematch | ai{domain,level,hull} | Ruby/Medium/Thresher | Ruby/Medium/Serpent |
| BroodRush | default | 0 | rematch | ai{domain,level,hull} | Ruby/Medium/Dolphin | Ruby/Medium/Orca |
| Broadside | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| AstroLeague | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| AstroLeague | r1 | 20298214 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| AstroLeague | r2 | 20298215 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Scurry | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Scurry | r2 | 20296215 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Scurry | remembered | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| DogFight | r1 | 20302214 | - | (not a mismatch) |  | 1 error(s) logged |
| DogFight | r2 | 20302215 | - | (not a mismatch) |  | 1 error(s) logged |
| WildlifeLiberation | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| WildlifeLiberation | r1 | 20301214 | - | (not a mismatch) |  | 1 error(s) logged |
| WildlifeLiberation | remembered | 0 | - | (not a mismatch) |  | 2 error(s) logged |
| Rampage | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Rampage | r1 | 20263214 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Rampage | r2 | 20263215 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Rampage | remembered | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Salvo | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Salvo | r1 | 20305214 | - | (not a mismatch) |  | 1 error(s) logged |
| Salvo | r2 | 20305215 | - | (not a mismatch) |  | 3 error(s) logged |
| Salvo | remembered | 0 | - | (not a mismatch) |  | 1 error(s) logged |
| Hijack | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Hijack | r1 | 20307214 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Hijack | r2 | 20307215 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Hijack | remembered | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Bends | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Bends | r1 | 20303214 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Bends | r2 | 20303215 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| Bends | remembered | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| ScarabScramble | default | 0 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| ScarabScramble | r1 | 20304214 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| ScarabScramble | r2 | 20304215 | - | (not a mismatch) |  | the game-over event never fired within the budget |
| ScarabScramble | remembered | 0 | remembered | humans[0].domain | Gold | Jade |

46 of 80 setups clean across 20 card(s) played (amoebius, full set)

"Clean" is the whole verdict: the seven smoke checks and the fidelity check. Rows marked "(not a mismatch)" are
setups whose MATCH did not finish (the game-over event never fired within 600 game seconds, or the runner's 420 s
limit came first) or logged an error; their shown, launched and seated stages were still read and agree, but there
was no end screen to read. They are the plain smoke's findings, listed in section 4.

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
  before it reads the ceiling. Verified on Amoebius: the same seed now re-opens with all four seats, and every
  `remembered` setup of the wide set is clean on seat count. Unity check: step 7 of the checklist entry.

### 3.2 OPEN (a decision): Play Again deals an unpicked arena AI another hull

- **Seen:** Regatta and Brood Rush, default setup. The AI seat nobody picked a hull for (the panel draws no hull icon
  on it) flew one hull in the first match and another after Play Again (Regatta: Thresher then Serpent; Brood Rush:
  Dolphin then Orca; the quick set's Regatta: Tiger Moth then Shrike). Team and level were unchanged.
- **Where:** the replay reloads the scene (`MultiplayerMiniGameControllerBase.ExecuteSceneReloadReplay`), the AI
  seats are spawned again, and `ServerPlayerVesselInitializerWithAI.ResolveAIVesselType` draws an unpicked arena seat
  from `PickAIVesselType` again. Nothing holds the first deal.
- **Not changed here:** whether a rematch should keep the dealt hulls is a design call for the arena's owner
  (Garrett). If it should, the first deal can be written back into `GameDataSO.RequestedAIVessels` on the first seat.

### 3.3 OPEN (a rule that is not enforced): more than three AI on one team

- **Seen:** Regatta, seed 20317215 (`r2`): the panel let five AI onto Ruby (one human on Jade, one AI on Gold), and
  the match seated exactly that. Faithful, so not a mismatch.
- **Where:** "at most three a team" (`SO_ArcadeGame.MaxPerTeam`, Garrett 2026-11-17) is applied as a TOTAL
  (`TeamSeatCap(teams)` = 3 x teams) by `MatchSeatCeiling` and `HandlePlayerCountSelected`; `AddAiToDomain` and
  `MoveAiToDomain` do not count the seats already on the team they add to.
- **Not changed here:** refusing the fourth seat on a team changes what the panel lets a host build.

### 3.4 Noted, by design: what the panel does not remember

Each AI's own level and an ally's picked hull come back as the card's level and an unpicked hull
(`RestoreRememberedRoster` says so), so `remembered` does not compare them. A pilot's own team is remembered, but
falls back to Jade when the re-opened card's domain count does not reach it
(`LaunchPreferenceRules.ResolvePilotDomain`); the run reports that case as `remembered humans[0].domain` when it
happens. Seen once: Scarab Scramble, seed 20304215 (`r2`): the pilot pressed Gold on the
seat card while the card's domain count was two, flew Gold (shown, launched, seated agree), and the re-opened card put
them on Jade. The seat card offers every team the CARD allows; the restore clamps to the domain COUNT, which a
pilot's own pick does not raise (`HandleDomainSelected`) though an AI placement does. Which of the two should give
way is a design call (the launch panel's owner).

### 3.5 Noted in passing

- `PlayerScoreCard.SetLocal` appends the literal " (you)" to the local pilot's name: a player-facing string in code,
  against the text rule. It is now one named constant with the same wording; giving it an authored field is its
  owner's change.
- A full house does not disable a domain tile's + AI button: the press is accepted and nothing is added (the
  refusal is logged on the ArcadeLaunch channel only).

### 3.6 Each finding, classified

| Finding | What it is | What a player sees | Reproduces from its seed? |
|---|---|---|---|
| 3.1 remembered roster lost a seat | A defect in the game's launch chain: `ArcadeGameConfigureModal.RestoreRememberedRoster` (now in `ArcadeGameConfigureModal.RememberedSetup.cs`). FIXED | Launch a solo card with AI on three teams (four seats); open it again: one AI is gone | Yes: Skim Race seed 20294215, twice before the fix (three seats); twice after it (four seats) |
| 3.2 rematch deals another hull | The game's own behaviour, not an Amoebius artefact (the hull is drawn in `ServerPlayerVesselInitializerWithAI.PickAIVesselType`, game code, on the replay's scene reload). A design decision, not a launch-chain defect | After Play Again on an arena card, an AI whose hull nobody picked flies a different hull | Yes: Regatta default in all three runs (a different pair of hulls each time: the draw is random); Brood Rush default once (played once) |
| 3.3 five AI on one team | The game's panel rule (`AddAiToDomain`, `MoveAiToDomain`): faithful, so not a mismatch. A rule decision | The host can stack a team past three; the match seats it | Yes: Regatta seed 20317215 built the same roster (five AI on Ruby) in the wide set and again on the pushed head; seed 20317214 put four on Ruby both times |
| 3.4 own team not remembered past the domain count | The game's restore rule (`LaunchPreferenceRules.ResolvePilotDomain` against a domain count `HandleDomainSelected` does not raise). A design decision | Pick Gold on a two-team card, play, open the card again: you are on Jade | Seen once, Scarab Scramble seed 20304215; not replayed (its matches run to the time limit on Amoebius) |
| Section 4: matches that did not finish | Not known yet: either the mode with these seats (one AI-flown pilot, or Medium AI) cannot end, or an Amoebius artefact. Needs the Unity run | - | Rampage, Hijack, Bends, Scarab Scramble: every setup played. Scarab Scramble again on the head |
| Section 4: "Projectile already released!" | Logged by game code; whether Unity logs it too is not known | Nothing visible in the run | Dog Fight and Salvo in two or three setups each |

No finding is a harness limit. The harness's own limits are the values a stage does not state (section 5 and
`unread` in each record): the end screen prints no AI level, and an unpicked arena AI draws no hull.

## 3b. The other 60 cards (played by two other sessions; their rows go here)

The wide set above covers 20 of the 91 rostered cards (Maelstrom is excluded). Two other sessions play the rest with
the quick setups (default + one random) on the merged parent branch. Their per-card table (the output of
`python3 Tools/Launch/smoke_report.py fidelity <dir> --markdown`) goes under this heading, and their totals join the
"Wide set" row of the table in section 2 as a row of their own.

<!-- OTHER-60-CARDS: paste the two sessions' tables below this line -->

## 4. The plain smoke's findings in the same runs (matches, not fidelity)

On Amoebius, with the AI flying every seat at time scale 4:

- **The match did not finish** (no game-over event within 600 game seconds, or within the runner's 420 real
  seconds): Rampage, Hijack, Bends and Scarab Scramble in all four setups; Astro League and Scurry in three of four;
  Broadside, Wildlife Liberation and Salvo in their default setup. The plain smoke plays these with Legendary AI on
  three seats; the fidelity run plays what the panel offers (often one pilot, or Medium AI), so some of these are
  "one AI-flown pilot alone cannot end this mode" rather than a fault.
- **An error was logged during the match:** "Projectile already released! Should not call twice!" in Dog Fight
  (`r1`, `r2`), Salvo (`r1`, `r2`, `remembered`) and Wildlife Liberation (`r1`, `remembered`).

These need a Unity run before anyone acts on them: a match that does not end on Amoebius may end in Unity.

## 5. What this does not prove

- **Unity.** Amoebius compiles the same game scripts, but loads scenes and prefabs, draws uGUI and runs Netcode with
  its own code. A mismatch it shows is in the game's logic and worth a look; a pass is not a Unity pass.
- **A party.** One host, offline. A guest's panel, a second human's seat and the replicated roster are not exercised.
- **The cards not played** (section 2), the weekly challenge, Maelstrom, Switchback's seed picker, the arena's
  vessel-selection modes other than "choose", the crew seats.
- **Random presses are a sample.** A pass says those presses were faithful; a failure is replayed from its seed.
- **The level an AI flies LIKE.** The run compares the level a seat was stamped with, not its flying.

## 6. Run it in Unity

Close the editor (one Unity per project), then from the checkout:

```
# quick: 6 cards x (default + 1 random)
Unity -batchmode -projectPath . -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run -smokeFidelity quick -smokeOut Logs/ModeFidelity -smokeQuit -logFile -

# full: every rostered card x (default + 2 random + remembered)
Unity -batchmode -projectPath . -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run -smokeFidelity full -smokeOut Logs/ModeFidelity -smokeQuit -logFile -

python3 Tools/Launch/smoke_report.py fidelity Logs/ModeFidelity
```

Or in the open editor: `FrogletTools > Build > Mode Smoke Test > Run Fidelity Quick Set` / `Run Fidelity Every Card`.
Without Unity: `python3 Tools/Launch/realplay_amoebius.py --set quick --jobs 3` (after
`dotnet build Port/src/CosmicShore.Player`).

## 7. Where it is

| What | Where |
|---|---|
| The run (play loop, probe, panel presses, verdict, console command) | `Assets/_Scripts/System/RealPlayFidelity/` |
| The Unity runner's fidelity branch | `Assets/_Scripts/Editor/Launch/ModeSmokeDriver.cs`, `ModeSmokeLauncher.cs`, `ModeSmokeReport.cs` |
| Config (quick cards, random setups, base seed, presses) | `Assets/_SO_Assets/Launch/ModeSmokeConfig.asset` (`ModeSmokeConfigSO`) |
| Report tool and its negative controls | `Tools/Launch/smoke_report.py` (`fidelity`, `self-test`) |
| The Amoebius runner | `Tools/Launch/realplay_amoebius.py` |
| Verdict tests | `Assets/_Scripts/Tests/Editor/RealPlayCompareTests.cs` |
| The fix | `Assets/_Scripts/UI/Modals/ArcadeGameConfigureModal.RememberedSetup.cs` (`RestoreRememberedRoster`) |
| How it works, what it checks and does not | `Docs/LAUNCH/SMOKE_TEST.md` |
| The Unity run still owed | `Docs/UNITY_VERIFICATION_CHECKLIST.md`, 2026-12-13 "Arcade real-play fidelity" |

## Appendix: every setup of the wide set

What each setup's panel showed when Start was pressed (teams in the order the lineup drew them). In every row the
launch data and the seats in the game scene agree with this column.

| Card | Setup | Seed | Presses | What the panel showed at Start | End screen |
|---|---|---|---|---|---|
| SkimRace | default | - | 0 | I1, 1 seats: Jade (you) | read, agrees |
| SkimRace | r1 | 20294214 | 8 | I1, 2 seats: Jade (you); Gold (AI Legendary) | read, agrees |
| SkimRace | r2 | 20294215 | 7 | I2, 4 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Medium) | read, agrees |
| SkimRace | remembered | - | 0 | I2, 4 seats: Jade (you, AI Medium); Ruby (AI Medium); Gold (AI Medium) | read, agrees |
| Regatta | default | - | 1 | I2, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Regatta | r1 | 20317214 | 11 | I2, 5 seats: Jade (you); Ruby (AI Hard, AI Medium, AI Medium, AI Medium) | read, agrees |
| Regatta | r2 | 20317215 | 9 | I2, 7 seats: Jade (you); Ruby (AI Hard, AI Hard, AI Hard, AI Hard, AI Hard); Gold (AI Hard) | read, agrees |
| Regatta | remembered | - | 1 | I2, 7 seats: Jade (you); Ruby (AI Hard, AI Hard, AI Hard, AI Hard, AI Hard); Gold (AI Hard) | read, agrees |
| Joust | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Joust | r1 | 20295214 | 8 | I1, 4 seats: Jade (you); Gold (AI Easy, AI Easy, AI Easy) | read, agrees |
| Joust | r2 | 20295215 | 8 | I4, 4 seats: Ruby (you); Gold (AI Easy, AI Easy, AI Easy) | read, agrees |
| Joust | remembered | - | 0 | I4, 4 seats: Ruby (you); Gold (AI Easy, AI Easy, AI Easy) | read, agrees |
| Switchback | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Switchback | r1 | 20306214 | 6 | I2, 2 seats: Jade (you, AI Medium) | read, agrees |
| Switchback | r2 | 20306215 | 9 | I2, 4 seats: Jade (you); Gold (AI Medium, AI Hard); Ruby (AI Medium) | read, agrees |
| Switchback | remembered | - | 0 | I2, 4 seats: Jade (you); Gold (AI Medium, AI Medium); Ruby (AI Medium) | read, agrees |
| BroodRush | default | - | 1 | I2, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| BroodRush | r1 | 20299214 | 11 | I2, 2 seats: Gold (you); Jade (AI Medium) | read, agrees |
| BroodRush | r2 | 20299215 | 12 | I2, 2 seats: Jade (you, AI Medium) | read, agrees |
| BroodRush | remembered | - | 1 | I2, 2 seats: Jade (you, AI Medium) | read, agrees |
| Bloomrush | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Bloomrush | r1 | 20313214 | 6 | I1, 2 seats: Gold (you); Jade (AI Hard) | read, agrees |
| Bloomrush | r2 | 20313215 | 9 | I1, 3 seats: Jade (you); Gold (AI Hard); Ruby (AI Easy) | read, agrees |
| Bloomrush | remembered | - | 0 | I1, 3 seats: Jade (you); Gold (AI Easy); Ruby (AI Easy) | read, agrees |
| Broadside | default | - | 1 | I2, 2 seats: Jade (you); Ruby (AI Medium) | match did not finish |
| Broadside | r1 | 20318214 | 8 | I2, 4 seats: Gold (you, AI Medium); Ruby (AI Hard); Jade (AI Medium) | read, agrees |
| Broadside | r2 | 20318215 | 11 | I2, 4 seats: Ruby (you, AI Medium); Jade (AI Medium, AI Medium) | read, agrees |
| Broadside | remembered | - | 1 | I2, 4 seats: Ruby (you, AI Medium); Jade (AI Medium, AI Medium) | read, agrees |
| AstroLeague | default | - | 1 | I2, 2 seats: Jade (you); Ruby (AI Medium) | match did not finish |
| AstroLeague | r1 | 20298214 | 12 | I2, 3 seats: Jade (you, AI Easy); Ruby (AI Medium) | match did not finish |
| AstroLeague | r2 | 20298215 | 9 | I2, 3 seats: Jade (you, AI Hard); Ruby (AI Hard) | match did not finish |
| AstroLeague | remembered | - | 1 | I2, 3 seats: Jade (you, AI Hard); Ruby (AI Hard) | read, agrees |
| Riposte | default | - | 0 | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | read, agrees |
| Riposte | r1 | 20358214 | 6 | I1, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Riposte | r2 | 20358215 | 8 | I2, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Riposte | remembered | - | 0 | I2, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Cleave | default | - | 0 | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | read, agrees |
| Cleave | r1 | 20300214 | 7 | I4, 4 seats: Gold (you); Jade (AI Medium, AI Medium); Ruby (AI Medium) | read, agrees |
| Cleave | r2 | 20300215 | 9 | I4, 4 seats: Ruby (you, AI Medium); Jade (AI Hard, AI Hard) | read, agrees |
| Cleave | remembered | - | 0 | I4, 4 seats: Ruby (you, AI Hard); Jade (AI Hard, AI Hard) | read, agrees |
| Scurry | default | - | 0 | I1, 1 seats: Jade (you) | match did not finish |
| Scurry | r1 | 20296214 | 6 | I2, 1 seats: Gold (you) | read, agrees |
| Scurry | r2 | 20296215 | 8 | I2, 4 seats: Jade (you, AI Easy); Ruby (AI Easy); Gold (AI Easy) | match did not finish |
| Scurry | remembered | - | 0 | I2, 4 seats: Jade (you, AI Easy); Ruby (AI Easy); Gold (AI Easy) | match did not finish |
| DogFight | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| DogFight | r1 | 20302214 | 9 | I2, 4 seats: Jade (you, AI Legendary); Ruby (AI Medium, AI Medium) | read, agrees (1 error logged) |
| DogFight | r2 | 20302215 | 10 | I3, 5 seats: Jade (you, AI Legendary); Ruby (AI Hard, AI Legendary); Gold (AI Medium) | read, agrees (1 error logged) |
| DogFight | remembered | - | 0 | I3, 5 seats: Jade (you, AI Medium); Ruby (AI Medium, AI Medium); Gold (AI Medium) | read, agrees |
| WildlifeLiberation | default | - | 0 | I1, 1 seats: Jade (you) | match did not finish |
| WildlifeLiberation | r1 | 20301214 | 8 | I3, 3 seats: Jade (you, AI Legendary, AI Medium) | read, agrees (1 error logged) |
| WildlifeLiberation | r2 | 20301215 | 6 | I1, 8 seats: Jade (you, AI Medium, AI Medium, AI Medium, AI Medium, AI Medium); Gold (AI Medium); Ruby (AI Medium) | read, agrees |
| WildlifeLiberation | remembered | - | 0 | I1, 8 seats: Jade (you, AI Medium, AI Medium, AI Medium, AI Medium, AI Medium); Gold (AI Medium); Ruby (AI Medium) | read, agrees (2 error logged) |
| Rampage | default | - | 0 | I1, 1 seats: Jade (you) | match did not finish |
| Rampage | r1 | 20263214 | 7 | I3, 3 seats: Jade (you, AI Hard); Ruby (AI Hard) | match did not finish |
| Rampage | r2 | 20263215 | 7 | I1, 3 seats: Jade (you, AI Hard, AI Hard) | match did not finish |
| Rampage | remembered | - | 0 | I1, 3 seats: Jade (you, AI Hard, AI Hard) | match did not finish |
| Salvo | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | match did not finish (1 error logged) |
| Salvo | r1 | 20305214 | 9 | I1, 3 seats: Jade (you, AI Hard, AI Medium) | read, agrees (1 error logged) |
| Salvo | r2 | 20305215 | 7 | I4, 6 seats: Jade (you, AI Medium, AI Medium, AI Medium); Ruby (AI Medium, AI Medium) | read, agrees (3 error logged) |
| Salvo | remembered | - | 0 | I4, 6 seats: Jade (you, AI Medium, AI Medium, AI Medium); Ruby (AI Medium, AI Medium) | read, agrees (1 error logged) |
| Hijack | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | match did not finish |
| Hijack | r1 | 20307214 | 7 | I1, 2 seats: Ruby (you); Jade (AI Medium) | match did not finish |
| Hijack | r2 | 20307215 | 9 | I3, 4 seats: Ruby (you); Jade (AI Easy, AI Medium); Gold (AI Medium) | match did not finish |
| Hijack | remembered | - | 0 | I3, 4 seats: Ruby (you); Jade (AI Medium, AI Medium); Gold (AI Medium) | match did not finish |
| Bends | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | match did not finish |
| Bends | r1 | 20303214 | 10 | I1, 2 seats: Jade (you); Ruby (AI Legendary) | match did not finish |
| Bends | r2 | 20303215 | 7 | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | match did not finish |
| Bends | remembered | - | 0 | I1, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | match did not finish |
| ScarabScramble | default | - | 0 | I1, 1 seats: Jade (you) | match did not finish |
| ScarabScramble | r1 | 20304214 | 8 | I2, 1 seats: Ruby (you) | match did not finish |
| ScarabScramble | r2 | 20304215 | 8 | I2, 2 seats: Gold (you); Ruby (AI Hard) | match did not finish |
| ScarabScramble | remembered | - | 0 | I2, 2 seats: Jade (you); Ruby (AI Medium) | match did not finish |
| Headlong | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Headlong | r1 | 20310214 | 7 | I2, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Headlong | r2 | 20310215 | 7 | I3, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | read, agrees |
| Headlong | remembered | - | 0 | I3, 4 seats: Jade (you); Ruby (AI Medium, AI Medium); Gold (AI Medium) | read, agrees |
| Waystation | default | - | 0 | I1, 2 seats: Jade (you); Ruby (AI Medium) | read, agrees |
| Waystation | r1 | 20319214 | 8 | I4, 3 seats: Jade (you); Ruby (AI Hard); Gold (AI Medium) | read, agrees |
| Waystation | r2 | 20319215 | 6 | I4, 6 seats: Jade (you, AI Medium); Ruby (AI Medium, AI Medium); Gold (AI Medium, AI Medium) | read, agrees |
| Waystation | remembered | - | 0 | I4, 6 seats: Jade (you, AI Medium); Ruby (AI Medium, AI Medium); Gold (AI Medium, AI Medium) | read, agrees |
