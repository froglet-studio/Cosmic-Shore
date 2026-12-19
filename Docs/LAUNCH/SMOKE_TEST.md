# The per-mode smoke test

**Every mode a player can launch is played once, by the AI on every seat, from the Bootstrap scene to the game-over
event, with nothing logging an error.** Blocker 19 in `Docs/LAUNCH/READINESS.md` §10 ("a per-mode smoke run in
Unity"). It runs in the Unity editor, in Play mode, with a window or headless; Amoebius is not involved.

Status (2026-11-05): **built, not yet run in Unity.** The C# passes the reference compile and `smoke_report.py`
passes its self-test with its negative control; nobody has played a mode with it yet. The first run is the
2026-11-05 "Mode smoke test" entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## What one mode's run checks

One fresh Play session per mode, so a mode's fault cannot leak into the next:

1. **Boot.** Enter Play in `Bootstrap.unity`; wait (180 s) for the menu to hold a local pilot. Offline (a local host on
   127.0.0.1, the `CosmicShore.OfflinePreferred` preference, put back after the run), as the soak runners play. The
   first-run privacy overlay is closed unanswered and the username step skipped, exactly as `SwitchbackSoakRunner`
   does: nothing is recorded, analytics stay off.
2. **Launch through the real pipeline.** The arcade launch modal's `SyncAllGameDataForLaunch` for an all-AI match:
   `SyncFromArcadeGame(card)`, the card's first hull, the intensity, `ConfigurePlayerCounts(players, 1)`, the domain
   count, the AI difficulty, then `GameDataSO.InvokeGameLaunch()`, which `SceneLoader` answers as it does for a person.
3. **Scene loaded** (the check): the active scene is the card's `SceneName`, its `MiniGameControllerBase` exists and
   every seat has a vessel (180 s).
4. **AI on every seat** (the check): Ready is pressed through the public `OnReadyClicked` (the HUD's button) until a
   turn runs (120 s); the host's hull is handed to the AI with `PilotControl.TrySetAIFlies` (the Third Eye's AI-flies
   switch, which also arms the mode's own steering and the Skim Race pilot). A seat a human flies at any sample fails it.
5. **An AI vessel moved** (the check): every seat's path length is sampled every 0.5 s; at least one AI hull must fly
   10 units (`movingDistance`). The summary reports how many did.
6. **The end condition fired** (the check): `GameDataSO.OnMiniGameEnd` raised within the budget (600 game seconds;
   matches are designed around 90). Ready is pressed again between turns; the host is handed back to the AI if a
   turn respawned the hulls.
7. **No errors** (the check): every `Error`, `Assert` and `Exception` the log receives from entering Play to being back
   in Edit mode (boot, match and teardown, counted separately) fails the mode. There is no allow-list: an error that
   is "always there" is fixed at its source or made a warning, never filtered here.

It never writes a vessel, prism, score, course, timer or end condition. It changes `Time.timeScale` (4 while a turn
runs, put back to 4 when a hit-stop or celebration resets it to exactly 1) and the offline preference.

**What it does not check:** a player build (IL2CPP, stripping; this is the editor, Mono), Relay, UGS, a second
client, a human's input, more than one intensity per mode, frame rate, what anything looks or sounds like, and any
mode a person cannot reach from the shipped rosters. It also does not go through the launch panel: it writes the
launch data itself. The fidelity run below does.

### The end conditions are the shipped ones

The only override path for a mode's win count is `Assets/Resources/EndConditionOverrides.asset`
(`EndConditionOverridesSO`, `/EndGameConditions`). It is a shipped asset, so the smoke never writes it: it plays the
real target at 4x instead. The summary records `endConditionsMatchBuild`: false means the editor's Live counts differ
from the Build baseline a player build ships (`EndConditionBuildRestore`), so that run did not play the shipped
targets. To shorten a mode for the smoke, do not edit that asset; lower `matchBudgetSeconds` only if the mode really
is that long.

## The fidelity run: what the launch panel shows is what plays

Added 2026-12-13 (Yash: "whatever is there in the config panel should come in the game"). The plain smoke above
writes the launch data itself, at one fixed setup, so it cannot see a panel that shows one thing and launches another.
The fidelity run is the same runner (`ModeSmokeLauncher`, one fresh Play session per entry, the same seven checks) with
the launch replaced: **every card is launched from its real launch panel**, several times, once per SETUP.

Status (2026-12-13): **played on Amoebius, not yet in Unity.** The quick set and a 20-card wide set (80 setups) ran
on Amoebius in the session that built it (results: `Docs/Reports/ARCADE_REALPLAY_FIDELITY.md`); the whole roster has
not been played anywhere yet. The Unity side passes the reference
compile; its first run is the 2026-12-13 "Arcade real-play fidelity" entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

### The setups of one card

| Setup | What is pressed |
|---|---|
| `default` | The card is opened through its own click handler (`ArcadeExploreView.SelectGame`), nothing is touched, Start is pressed. On an arena card the hull picker's Select is pressed first: the panel holds Start until a hull is confirmed. The default also presses **Play Again** on the end screen (the rematch check, `fidelityRematch`). |
| `r1`, `r2`, ... | `fidelityPresses` seeded-random presses first (`RealPlayPanelDriver`): the intensity row's pips, an open seat or a tile's + AI, an AI's ✕, the seat card's team tiles for the pilot's own seat or a selected AI's, the AI difficulty row for every AI or a selected AI's, the arena carousel's arrows for the pilot's hull or a selected AI's. The seed is `fidelityBaseSeed + mode id x 1000 + n`, and is in the report. |
| `remembered` (full set only) | The card is opened once more and started untouched: what the panel REMEMBERS from the launches before it must also be what plays. |

Every press is a `Button.onClick` on the panel's own button (the event a pointer or a pad's Submit raises), and a
button that is hidden or not interactable is not pressed. Nothing writes `ArcadeGameConfigSO` or `GameDataSO`. The
seat-count and domain-count steppers (`pcStepper`, `dcStepper`) are not wired in the shipped menu scene, so they are
not pressed: seats change by adding and removing AI, as they do for a player.

### The four stages

Each setup records four stages with the same fields (`intensity`, `seatCount`, `domainCount`,
`humans[{clientId, name, domain, hull}]`, `ai[{ordinal, name, domain, level, hull}]`), each read where a player or the
match gets it (`RealPlayProbe`):

| Stage | Read from | When |
|---|---|---|
| `shown` | The panel's WIDGETS: the lit pip of the intensity row; each taken pedestal's team (the pool of light's tint matched against the live palette), name, status line ("Hard AI", matched against the lineup's authored names) and hull icon (matched against the vessels' icons). Never the panel's config. | The moment Start is pressed |
| `launched` | `GameDataSO`: `SelectedIntensity`, `SelectedPlayerCount`, `RequestedAIBackfillCount`, `RequestedAIDomains` / `Difficulties` / `Vessels`, `LaunchDomains`, `RequestedDomainCount` | `ArcadeGameConfigureModal.LaunchDataSynced`, raised right after `SyncAllGameDataForLaunch` |
| `seated` | The game scene: each `Player`'s replicated `NetDomain`, the hull its vessel is, the level stamped on its AI pilot (`GameDataSO.AIDifficultyFor`, the one every handicap reads), and the intensity the arena was BUILT for (`Cell.BuiltIntensity`, the place of the cell's config in its intensity list). Where the mode's cell is not picked by intensity, it is `GameDataSO.SelectedIntensity` as the controller reads it in the scene, and the record says so. | Every shown seat has a vessel, before Ready |
| `reported` | The scoreboard's TEXT: its mode line ("Skim Race - Intensity 2") and each pilot row's name and team-and-hull line ("Ruby  ·  Squirrel"), parsed back through the board's own templates | Once the board draws a row for every seat after the game-over event |

A value a stage does not state is recorded as not stated (0 or "") with the reason in `unread`, and is not compared:
the end screen prints no AI level; an AI seat on a card that offers no difficulty says only "AI"; an arena AI seat
nobody picked a hull for draws no hull icon.

**A setup fails when any stage differs from `shown`**, naming the card, the setup, the seed, the stage, the field and
both values (the eighth check, `ModeSmokeResult.FidelityFailure`; `RealPlayCompare`). The launch lists are compared
seat by seat (entry i is AI seat i on the panel); the seated and reported AI are compared as a set, because the match
and the end screen order them their own way. A stage that was never read fails the setup too (a match that does not
end by itself still reaches its end screen: the next section). After Play Again the
re-seated pilots are compared with the first match's (`rematch`): every team, every level and every hull the panel
showed. One value is not held there: the hull of an AI seat the panel showed NO hull for (an arena seat nobody picked
one for). The match deals that seat a hull at random (`PickAIVesselType`) and the rematch's scene reload deals again,
so another hull contradicts nothing the panel showed; it is listed ("Play Again dealt ... another hull", `dealtAgain`
on the record), never failed. Whether a rematch should keep the first deal is a design decision
(`Docs/Reports/ARCADE_REALPLAY_FIDELITY.md`, 3.2). The `remembered` setup is also compared with the
launch before it (`remembered`): the panel must re-open on that launch's intensity, seat count and the pilot's own
team. Each AI's own level, an ally's picked hull and where a default AI seat stands are not remembered by design
(`RestoreRememberedRoster`), so they are not compared.

### A match that does not end by itself

The run hands the pilot's seat to the AI (the Third Eye's AI-flies switch) and waits for the game-over event. Some
matches never raise it that way: in a score race the mode's own scoring pilot is armed only on seats that were CREATED
as AI (`if (p == null || !p.IsInitializedAsAI) continue;` in `JackstrawHunter`, `HarvestReaper`, `KelpwoodHunter`,
`CoronaStinger`, `ShatterplaneSquarer`), so a card launched with the pilot alone has nobody who scores. On
2026-12-13, 35 of the first 170 setups played on Amoebius (about one in five) stopped at the budget or the runner's
limit with no end screen, which left the `reported` stage unread on exactly the cards a person would launch alone.

So a fidelity setup gives the match its budget (`matchBudgetSeconds`, 600 game seconds; `budget=` on the console
command; `--budget` on the Amoebius runner) to end by itself, and then **raises the game's own turn-end event**:
`GameDataSO.InvokeGameTurnConditionsMet()`, the call `TurnMonitorController` makes when a monitor's end condition is
met. The mode's own chain runs from there (turn, round, winner, final scores, scoreboard), and the end screen it
draws is read and judged like any other. Nothing else of the match is written: no score, no end condition, no vessel.

- The entry counts the raises (`turnEndsRaised`, on the setup's `fidelity` block and on the entry) and its notes say
  "the match had not ended by itself after ... : the run raised the game's turn-end event to reach the end screen".
  `smoke_report.py fidelity` names those setups under its tables; `arcade_fidelity.py` counts them ("the run ended").
- It is **not a failure**: what the panel showed, what was launched, who was seated and what the end screen reports
  do not depend on how the match ended. Whether a mode's match ends by itself is the plain smoke's sixth check, and
  the plain smoke never ends a match.
- Every card today is one round of one turn (all 95 controllers serialize `numberOfRounds: 1` and
  `numberOfTurnsPerRound: 1`), so one raise ends the match. A card with several turns would get a short turn each, up
  to four raises; a match that still shows no game-over 90 real seconds after the budget stops as before, with no end
  screen, and fails the setup ("... and raising its turn-end event N time(s) did not bring it").
- **A race is never ended by the run.** A gate race (23 cards) and Skim Race end only when a racer reaches the
  objective: `GateRaceController.OnTurnEndedCustom` and `SkimRaceController.OnTurnEndedCustom` return unless the
  scoring rule's `IsObjectiveReached` says so, and a turn that ends with nobody finished sets up a new round
  (`MiniGameControllerBase.EndRound`). A raised turn end there does not end the race, it restarts it (found on
  2026-12-13: under `--budget 90` Warpline never finished in 4 of 4 setups after four raises, and eight other races
  finished only in a later round). So the run raises nothing in a race: `RealPlayRun.EndsOnlyOnItsObjective` names
  those controllers, the result says `endsOnItsObjective`, and the race gets its own budget to finish by itself
  (`raceBudgetSeconds`: `racebudget=` on the console command, `--race-budget` on the Amoebius runner, by default the
  config's `matchBudgetSeconds` whatever `--budget` says). A race nobody finishes in that time fails the setup ("the
  race ran ... and no racer finished it"). `check_arcade_contract.py` fails a card whose controller gates its end on
  `IsObjectiveReached` and is not named there (rule `turns`), so a new race family cannot be missed.
- `fidelityEndsMatchAtBudget` on the config (default on), `end=0` on the console command and `--no-end` on the
  Amoebius runner turn it off: the setup then stops at the budget and its `reported` stage is not read.
- Because the four readings do not depend on how the match ended, **a small budget makes the whole sweep fast**:
  `--budget 90` (or `arcade_fidelity.py --realplay full --match-seconds 90`) ends every match that is not a race
  after at most 90 game seconds, about 23 real seconds at time scale 4. A race takes what it takes (50 to 240 game
  seconds on 2026-12-13).

### What it does not check

A party of more than one human (the run is one host, offline); a guest's panel; the weekly challenge's pinned terms;
Maelstrom (excluded, as above); Switchback's seed picker; the arena's vessel-selection MODE (the run leaves it on
"choose"); the crew seats; AI pilot names and portraits; scores and ranking; anything a setup's random presses did not
reach (a failure is replayed from its seed, a pass says only that those presses were faithful). Whether an AI flies
LIKE its level is the AI's own tests' job: this checks the level it was seated with.

### Run it

In the editor: `FrogletTools > Build > Mode Smoke Test > Run Fidelity Quick Set` (the config's six fidelity cards,
default + one random each) or `Run Fidelity Every Card` (every rostered card: default, `fidelityRandomSetups` randoms,
remembered). Results in `Logs/ModeFidelity/`.

Headless (one Unity per project: close the editor, or use another checkout):

```
# quick: 6 cards x 2 setups
Unity -batchmode -projectPath <checkout> -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run \
  -smokeFidelity quick -smokeOut Logs/ModeFidelity -smokeQuit -logFile -

# full: every rostered card x (default + 2 random + remembered)
Unity -batchmode -projectPath <checkout> -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run \
  -smokeFidelity full -smokeOut Logs/ModeFidelity -smokeQuit -logFile -
```

`-smokeModes SkimRace,Joust` narrows either to named cards.

With an editor already open, start it from the two menu items (by hand, or through the `unity` CLI's way of
executing a menu item: `unity --help` for the installed version is authoritative, `Docs/unity-cli-setup.md`). `Run()`
reads its options from the editor's command line, so it is the batchmode entry only. Do not poll the run with `eval`:
`Logs/ModeFidelity/summary.json` is rewritten after every setup, read that.

`bash Tools/Build/verify_unity.sh --project <full worktree> --filter RealPlayCompareTests` compiles with the real
editor and runs the verdict's EditMode tests (`RealPlaySmokeEntryTests` and `ModeSmokeReportTests` with further
runs); it does not play matches. `RealPlayCompareTests` needs only `CosmicShore.RealPlay`, so it also runs with no
Unity: `DOTNET10_ROOT=$HOME/.dotnet10 bash Tools/Build/prisma_edit_mode_tests/run.sh
Assets/_Scripts/Tests/Editor/RealPlayCompareTests.cs`.

Then:

```
python3 Tools/Launch/smoke_report.py fidelity Logs/ModeFidelity            # per card: setups, clean, mismatches by field; exit 1 on any
python3 Tools/Launch/smoke_report.py fidelity Logs/ModeFidelity --markdown # the same two tables for a report
python3 Tools/Launch/smoke_report.py fidelity Logs/ModeFidelity --setups   # plus one row per setup: what its panel showed at Start
                                                                           # ("I4, 3 seats: Jade (you); Gold (AI Hard); Ruby (AI Easy)")
                                                                           # and whether launched, seated, end screen and Play Again agree
python3 Tools/Launch/smoke_report.py check    Logs/ModeFidelity            # one row per card (fidelity-<mode>), the seven checks included
```

`smoke_report.py` compares the four stages AGAIN from the recorded facts (its own copy of the rules), so a result
that lists no mismatch while its stages differ still fails. Its self-test holds the negative controls: a faithful
setup passes; nine spoiled ones fail and name their field (the panel showed intensity 4 and the match ran 1; the end
screen put an AI on another team; an AI shown Hard seated Easy; ...).

**How long:** not measured in Unity yet. On Amoebius (a 4-core, 16 GB cloud machine, three players at once) a setup
whose match ends by itself takes 35 to 250 real seconds; one whose match does not runs to the budget first (600 game
seconds, 150 real seconds or more at time scale 4) and is then ended by the run. With the default budget the quick
set took 7 minutes (12 setups) and 20 cards x 4 setups took 88 minutes, so the whole roster (90 playable cards x 4
setups on 2026-12-13) is six to seven hours there. **With a small budget it is far shorter:** at `--budget 90` the
whole roster (360 setups) took 56, 64 and 80 minutes on three such machines with 30 cards each (`--share 1/3`, `2/3`,
`3/3`): about 200 machine-minutes; on the one machine where each setup was timed, a setup took 80 real seconds at
the median. A race keeps its own budget whatever `--budget` is and finished in 33 to 239 game seconds. The runner's
own limit for one setup allows for that race budget, so it is 645 s at any `--budget` (`setup_timeout`; `--timeout`
overrides it; during the sweep it was 453 s).
Four cards did not finish inside the limit with several seats, because their match plays far slower than the rest
(`Docs/Reports/ARCADE_REALPLAY_FIDELITY.md`, 4.3). Play such a card again by itself (Astro League: 428 s), with a
longer limit (`--timeout 1800`: Redline, 626 s for its slowest setup) or with a shorter match (`--budget 30`: Tollway
and Wrecking Ball, 49 to 138 s a setup). In Unity each setup is a Play session from Bootstrap at time scale 4, so
expect the plain smoke's one to three minutes each: about half an hour for the quick set, and a night for the full
set at the default budget. Run the quick set on a change to the launch panel, the full set overnight, and a
small-budget sweep whenever a batch of new cards lands.

### Without Unity: the same run on Amoebius

The probe, the panel driver and the play loop are runtime code (`Assets/_Scripts/System/RealPlayFidelity/`, editor
and development builds only), so the same run plays in a running game through the `fidelity` console command
(`fidelity <Mode> <default|seed> <out.json> [rematch]`, the diagnostics HUD's command box or Amoebius's control port):

```
dotnet build Port/src/CosmicShore.Player
python3 Tools/Launch/realplay_amoebius.py --set quick --out Logs/ModeFidelityAmoebius --jobs 3
python3 Tools/Launch/realplay_amoebius.py --set full  --out Logs/ModeFidelityAmoebius --jobs 3
python3 Tools/Launch/realplay_amoebius.py --set full  --out Logs/ModeFidelityAmoebius --jobs 3 --budget 90   # the fast sweep
python3 Tools/Launch/realplay_amoebius.py --set full  --out Logs/ModeFidelityAmoebius --jobs 3 --budget 90 --share 2/3   # one machine's share of it
python3 Tools/Launch/smoke_report.py fidelity Logs/ModeFidelityAmoebius
```

Or all of it in one command, built, played and judged (`Docs/claude/TESTING_AND_CI.md`):
`python3 Tools/Build/arcade_fidelity.py --only realplay --realplay full --match-seconds 90`.

One fresh headless player per setup, one throwaway profile per card, offline. A player uses 3.3 to 4 GB, so three at
once on a 16 GB machine (four ran out of memory). `--modes A,B,C` plays named cards; `summary.json` is rewritten after
every card, and `--collect` rebuilds it from a stopped run's raw results. `--share K/N` plays the K-th of N equal
shares of the cards (every N-th card), so N machines given `1/N` to `N/N` play every card once between them; each
machine judges its own folder (`arcade_fidelity.py` takes the same flag). A setup that passes the runner's time limit
is ended with `fidelity stop`, so the stages it had read are still recorded. Each card's player listens on a control
port of its own, counted up from `--port` (47810): a second run on the same machine needs another `--port`, and the
runner refuses to start on a port something already answers on (two runs that share a port share a player, and both
fail). A mismatch Amoebius shows is in the game's own code path (the same `Assets/_Scripts`) and is worth a look; a
pass there is not a Unity pass (scene loading, uGUI and Netcode are the engine's own).

### Adding a card

Nothing to register: a card on the rosters is played by the full set the day it is listed. Put it in
`fidelityQuickModes` only when its panel offers something the six there do not.

## What it plays

`Assets/_SO_Assets/Launch/ModeSmokeConfig.asset` (`ModeSmokeConfigSO`, `FrogletTools > Build > Mode Smoke Test >
Select Config`):

- **Rosters**: `ArcadeGames` and `ArenaGames`, the lists players launch from. Every card on them is played, so a new
  card is smoked the day it is listed. On 2026-11-05 that is 41 cards: 40 played, 1 skipped.
- **Excluded, with the reason** (reported as `skipped`, never `passed`):
  - **Maelstrom**: it chains Skim Race, Joust and Crystal Capture across scene loads and ends on the whole shuffle;
    each member mode is smoked on its own. Smoking Maelstrom itself needs a driver that follows its scene changes.
- **Not on a roster, so not played**, listed in every summary as `uncoveredBuildScenes`: `MinigameTandava` and
  `MinigameTandavaSevering` (Tandava is unlisted since 2026-10-25, `TANDAVA.md`).
- **Quick set**: Skim Race (the Skim Race pilot), Joust (enemy-seeking) and Switchback (a gate race, the Dolphin).
- **Defaults**: intensity 1 (clamped to the card), 3 seats (clamped to the card's seat range: an arena card seats one
  pilot per hull), Legendary AI, time scale 4. Per-mode `overrides` change intensity, seats or budget.

Every rostered hull carries an `AIPilot` (checked 2026-11-05 against `Assets/_Prefabs/Spacevessels/*.prefab`), so no
card is excluded for want of an AI. A mode whose AI cannot finish in the budget fails as a timeout: that is a
finding about the mode, not a reason to exclude it. Grizzly Charge (on the roster, on `DogFightController`) is played
like any other card.

## Why an `-executeMethod` runner and not a PlayMode test

- **It is how this project already plays real matches headless.** `SwitchbackSoakLauncher`, `ThresherTimeSoakLauncher`
  and Froglet Compute's trainer (`Tools/Compute/unity/FrogletComputeTraining.cs`) all enter Play from Bootstrap from an
  `-executeMethod` entry; the smoke is the same flow made general, not a parallel launch path.
- **A PlayMode test cannot reach the game code here.** The game is in `Assembly-CSharp`, which no asmdef can
  reference, and the project keeps its tests in `Editor/` folders without an asmdef for that reason
  (`Docs/claude/PROJECT_STRUCTURE.md`). `-testPlatform PlayMode` would need NUnit compiled into `Assembly-CSharp`.
- **The game must boot from Bootstrap** (AppManager, Reflex project scope, auth, Netcode); the PlayMode runner starts
  each test in its own scene.
- **It stays out of the EditMode Run All.** An EditMode `[UnityTest]` that yields `EnterPlayMode` would add an hour of
  matches to every Run All (and to the guard's EditMode job).
- The decision logic is still unit-tested: `Assets/_Scripts/Tests/Editor/ModeSmokeReportTests.cs` (EditMode, fast)
  holds the verdict, the JUnit escaping and the redaction.

The cost: the harness writes its own JUnit XML instead of the test runner's, and a GameCI `unity-test-runner` step
cannot run it. GameCI's **image** can, the way PR #1695 runs the editor (below).

## Run it

### In the editor

`FrogletTools > Build > Mode Smoke Test > Run Quick Set` (three modes, a few minutes) or `Run Every Mode` (40 modes;
an estimate of one to three minutes each, not yet measured). Leave the editor alone while it runs; the Console prints one line per mode and
the files land in `Logs/ModeSmoke/` (git-ignored).

### Headless

```
Unity -batchmode -projectPath <checkout> \
  -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run \
  -smokeModes quick -smokeOut Logs/ModeSmoke -smokeQuit -logFile -
```

- `-smokeModes`: `all` (default), `quick`, or names: `SkimRace,Joust,Switchback`. An unknown name stops the run (exit 3).
- `-smokeOut`: the result folder. `-smokeConfig`: another config asset. `-smokeQuit`: exit when done.
- **Never add `-quit`**: Unity would exit as soon as `Run` returns, before the first match.
- `-nographics` is not recommended where a GPU exists: a mode that errors without a graphics device fails the
  smoke. On a GPU-less CI runner it is the only option; read the first failures with that in mind.
- One Unity per project: close the editor (or use another checkout, as `verify_unity.sh` requires).

Exit codes: `0` every mode that ran passed (skips allowed), `1` a mode failed or never ran, `3` the run could not
start (no config, an unknown mode name).

### The files

| File | What |
|---|---|
| `summary.json` | the run: commit, Unity version, time scale, `endConditionsMatchBuild`, `uncoveredBuildScenes`, and one entry per planned mode (written before the first match, rewritten after each, so a crash leaves what finished and names what never ran) |
| `modes/<Mode>.json` | one mode's facts: `inBuild`, `reachedMenu`, `sceneLoaded`, `turnStarted`, `seats`, `aiSeats`, `movingSeats`, `gameEnded`, `errors`, `exceptions` (boot / match / exit), `gameSeconds`, `wallSeconds`, `notes`, the first 8 errors |
| `junit.xml` | one `testcase` per mode: failure with the first failed check, `skipped` with the exclusion reason |

A fidelity run writes the same files with one entry per SETUP (`modes/<Mode>.<setup>.json`, test case
`<Mode>.<setup>`); each entry also carries `setup`, `setupLabel`, `seed` and `fidelity` (the presses, the four stages,
the mismatches).

Error lines are cut to one line of 300 characters and anything token-shaped (40+ unbroken characters, a URL's query)
is replaced before it is written: the files are CI artifacts on a public repository.

### Into the Launch Console

```
python3 Tools/Launch/smoke_report.py check   Logs/ModeSmoke   # table; exit 1 if a mode failed or never ran
python3 Tools/Launch/smoke_report.py records Logs/ModeSmoke   # the launch-status records, validated
python3 Tools/Launch/smoke_report.py publish Logs/ModeSmoke --dry-run
python3 Tools/Launch/smoke_report.py publish Logs/ModeSmoke  # one record per mode on launch-status
python3 Tools/Launch/smoke_report.py self-test
```

One record per mode, id `smoke-<mode>` in kebab case (`smoke-skim-race`, `smoke-wildlife-liberation`), platform
`quality`, kind `gate`, result `success` / `failure` / `skipped` (`Docs/LAUNCH/STATUS_CONTRACT.md`). The tool judges
each mode again from the facts, independently of the editor's `status`: a "passed" entry with an exception publishes
a failure, a mode that never ran publishes a failure, a skip with no reason publishes a failure. A record carries
counts and the first failed check, never error text. The self-test proves all of that, with the exception case as
its negative control, and runs in `launch-tools-check.yml` on every change under `Tools/Launch/`.

## In CI, once a Unity licence exists

Nothing here runs in CI yet: no workflow has a Unity licence (READINESS blocker 4; PR #1695 holds the GameCI compile
job and waits for `UNITY_EMAIL` / `UNITY_PASSWORD` in the `unity-ci` GitHub Environment). This PR does not touch
`bleeding-edge-guard.yml`. The change, for whoever lands it after #1695:

1. **A container script beside #1695's** (`Tools/CI/unity_compile_in_container.sh`): the same licence activation and
   return, then, instead of `-runTests`:
   `unity-editor -batchmode -nographics -projectPath "$PROJECT" -executeMethod CosmicShore.Editor.ModeSmokeLauncher.Run
   -smokeModes "${SMOKE_MODES:-all}" -smokeOut "$PROJECT/mode-smoke" -smokeQuit -logFile - | tee "$PROJECT/mode-smoke.log"`.
   Better still, give #1695's script a mode argument so activation lives in one place (ask Shombith, who heads tooling).
2. **A `mode-smoke` job** in the guard (or a `launch-mode-smoke.yml` with `workflow_dispatch` and a nightly
   `schedule`), `needs:` the Unity compile job, `environment: unity-ci`, on the same pinned `UNITY_IMAGE`, with the
   Library cache, `timeout-minutes: 180` for `all` (use `-smokeModes quick` on pull requests). It uploads
   `mode-smoke/summary.json`, `junit.xml` and `modes/` (not the editor log: it is the whole console of a run on a
   public repository) and runs `python3 Tools/Launch/smoke_report.py check mode-smoke` as its verdict.
3. **A publish job**, `needs: mode-smoke`, `if: always()`, `permissions: contents: write`, no Unity secrets: download the
   artifact and run `smoke_report.py publish mode-smoke` (with `--dry-run` on pull requests). If the summary is missing
   (the editor never started) the tool exits 2 and publishes nothing; the compile job's own record says why.
4. **Make it required**: in the "Protect trunks" ruleset (repo settings, an admin: Shombith), add the `mode-smoke` job's
   check name to the required status checks, once two runs on `bleeding-edge` have been green. A required check that
   is skipped (no licence) blocks merges, so add it only after the licence is in place. Until then run it by hand
   before every release candidate (`-smokeModes all`) and publish its records.

Hosted runners have no GPU, so the CI run is `-nographics`; a failure that only appears there is checked in a
windowed editor run before anything is changed for it.
