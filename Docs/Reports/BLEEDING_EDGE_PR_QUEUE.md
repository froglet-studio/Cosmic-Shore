# Branches waiting to go into `bleeding-edge`

**Status: 2026-12-01, 23:41 IST. No PR is open for any branch below, and none is ready.** `bleeding-edge` was
`cc9d654828`. Yash asked for finished work to go into `bleeding-edge` through PRs, and decides on each merge. This file is
the team's copy: update it here, not in a private note. Check every head again before acting on it.

Heads, file counts and files changed on both sides come from GitHub. Compile, test and lane results are what each
branch's session reported, unless this file says otherwise. **No branch has had a Unity compile or a Unity edit-mode
run, and none has been tested merged with `cc9d654828`.**

## What `bleeding-edge` has now

| PR | What | State |
|---|---|---|
| [#2496](https://github.com/froglet-studio/Cosmic-Shore/pull/2496) | `72e3961b56`: the lobby 429 and polling fixes (B31), Swordfish seats, multiplayer test players, the Tiger Moth fun pass, the Gyroid fix | Merged as `6423177d83`, after its Static validation had failed |
| [#2498](https://github.com/froglet-studio/Cosmic-Shore/pull/2498) | Fixes the check that failed on #2496 | Merged as `cc9d654828` |
| [#2495](https://github.com/froglet-studio/Cosmic-Shore/pull/2495) | Four multiplayer commits, all included in #2496 | Open, no longer needed. Do not merge it. Yash decides whether to close it |

- **The guard on `cc9d654828` passed, but CI did not compile it in Unity.** The licence did not activate, so it ran the
  reference compile on player code only. Details: `TRUNK_HEALTH.md`, incident of 2026-12-01.
- Unity reportedly compiled `72e3961b56` with 0 errors in Yash's editor. `cc9d654828` differs from it only in
  `Tools/Build/author_glasshouse_assets.py`. A compile is not a test.
- **Edit-mode tests** ran on the older `1800adcfd4`, which lacks the B31 and Redline fixes. The run covered 65 test
  groups, not the full suite: **865 of 875 passed**. The full run was stopped at 45 minutes with no result. The failures:
  - `AnglerFundamentalsTests.AtFullChargeAHunterBitesEveryFourTenthsOfASecond`
  - `EnumIntegrityTests.VesselClassType_HasExpectedMemberCount`
  - `FleetOrderTests.TheHangarList_LeadsWithTheSixNamedVessels`
  - `JacksScalingTests.OffAVesselEveryNumberIsTheRestingOne` and `.TheEndpointsAreTheLabsCurves`
  - `SparrowBarrelRollStickTests.TheRollReadsTheRightStick_NotTheLeft`
  - `TouchControlsTests.BothTriggersPulledRaisesWhatAPadRaises_AndLettingGoReleasesIt` and its "4.4in 720p phone" case
  - `ArenaSeatingTests.ArenaCard_SeatsEachHullOnceInTheWholeMatch` (expected 9, got 4)
  - `RedlineHeatTests.Grade_boundaries`. `f79b9988c4` is meant to fix it; not confirmed.

  The first eight also failed that morning. The last two have not been run on the older `33e67613bd`.
- **Still owed on the commit Yash tests:** the full suite, and `RedlineHeatTests`, `UgsRequestPolicyTests`,
  `PartyRefreshRecoveryTests`, `DustTubesTests` and `ArenaSeatingTests`. Also the three-person Swordfish match, the
  two-PC party checks, a player build, the crash on exit, and a comparison with the older `bleeding-edge`.

## Rules for every branch

1. **Before a C# branch's PR opens**, Unity must compile the exact result of merging it with the latest
   `bleeding-edge`, and its tests must run on that result. A failed or missing test goes to Yash. After each merge,
   check the remaining branches again. Docs-only branches need no Unity compile.
2. **Run a new lane check on the exact head** (`approvals.py check`). Existing results used an older `bleeding-edge`.
   If it reports a collision nobody has decided on, Yash decides. Do not edit files just to avoid one. Record the head,
   the `bleeding-edge` commit, the full output and the exit code.
3. **Put each PR's missing checks first in its text.** A green `pr-compile` or guard is not proof of a Unity compile.
4. **Fix wording before the PR opens.** The 2026-12-01 arcade kit direction is Yash's account of Garrett's direction, and
   Garrett has not confirmed it. Do not write "Garrett ruled" or "Garrett said" about it. The vessel order and the L5
   omni crystal idea are not rulings. Whether a Charge hit switches abilities off, or leaves them working but harmless
   (`SILENCE.md`), is not settled: do not change silence because of it. Garrett's 2026-11-17 rulings in
   `Docs/ArcadeRestructure/PLAN.md` are separate.
5. **Review work built from a wrong brief first.** A brief told the Dolphin, Squirrel and Swordfish sessions to build
   "what follows directly from Garrett's words", which is not what Yash's message said. Do not describe that work as
   requested by Yash or Garrett.
6. One Unity job at a time on Yash's PC, with no heavy job while Yash is testing.

## The branches

All are `claude/<name>`. "Matrix" is `SIX_VESSEL_MATRIX.md`, and "checklist" is `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

| Branch | Head | Files (C#) | Also changed on `bleeding-edge` | Queue |
|---|---|---|---|---|
| `thresher-games-c273fc` | `3f3dbd307d` | 44 (14) | matrix, checklist, `EndConditionOverridesSO.cs` and its asset | In, not ready |
| `swordfish-games-acb941` | `5f4322f013` | 16 (6) | checklist | In, not ready |
| `dolphin-games-351a94` | `d5a0c7894d` | 13 (4) | checklist | In, not ready |
| `sparrow-games-5d1f60` | `cfa3c94fae`, not final | 45 (6), 1 scene, 4 prefabs | matrix, checklist | Out |
| `squirrel-games-192f41` | `13c6c9576e` | 72 (12), 1 scene | matrix, checklist, `EndConditionOverridesSO.cs` and its asset | Out |
| `tigermoth-games-f50212` | `2f5794b7b2` | 14 (7) | matrix, checklist | Out |
| `garrett-arcade-kit-ruling` | `497a7d017c` | 3 (0) | none | Out |

See a branch's changed files: `gh api repos/froglet-studio/Cosmic-Shore/compare/bleeding-edge...claude/<name> --jq '.files[].filename'`

**Work that overlaps:**
- Thresher and Squirrel both change `EndConditionOverridesSO.cs`, `EndConditionOverrides.asset` and
  `EndConditionOverridesWindow.cs`. The second one in must keep both sets of rows, then run the jackstraw, harvest and
  treeline generators with `--check` on the merged tree.
- Swordfish adds toast 403. Squirrel adds toast 210 and game mode 128. As of the last fetch, these were free on
  `bleeding-edge` and on the 70 most recent unmerged branches checked (automated ones skipped). Check again before each PR.
- All six vessel branches change the checklist. On `6423177d83`, only Squirrel reportedly conflicted (matrix and
  checklist). Nobody has tested the branches merged together.

### Thresher
- **Yash's decision (2026-12-01): "Yes, compare first".** The PR waits until its AI is compared with the older one on
  `claude/ms-ai-thresher` (`e9e0901033`, no PR). Both branches change `HaulSettings.asset`, `HAUL.md`, `HARVEST.md`
  and `author_haul_assets.py`. The reply does not answer decision 9 in
  `ArenaHandoff/GARRETT_HANDOFF_2026-11-25.md`, choose an AI, or start a run. Do not say either AI is better.
- **The plan:** [`Docs/AI_SYSTEM/THRESHER_AI_COMPARISON_PLAN.md`](../AI_SYSTEM/THRESHER_AI_COMPARISON_PLAN.md). Harvest
  can be compared, but Haul cannot without changing an AI. **Open for Yash:** is Harvest only enough? **Open for Yash or
  the AI plan's owner:** is this hand-run check allowed while Compute is paused?
- **Checked:** both assemblies compiled outside Unity (`42778a72c9`), and also merged with an older `Ys-bleeding-edge`
  (`38ee8a0026`). The haul, jackstraw, harvest and riposte `--check` runs passed on the branch. Lane checks: no collision.
- **Missing:** `HaulTests`, `JackstrawTests`, `HarvestTests`; first Unity runs of Haul, Jackstraw and Harvest;
  multiplayer. Not checked: whether the AI plants its ball while approaching or starting a lap of a hoop in Haul. Watch
  for it on the first flight. Haul's card still shows bales. There is an open question **for** Garrett about Jackstraw's
  Magnet.
- **Wording:** merging Haul and Harvest is only a proposal. Jackstraw's lab figure is about one strike per pilot every
  1.5 to 4 s, not 2 to 3 s (also in `JACKSTRAW.md` and its approval entry). "56 a minute at every AI level" is from the
  old hunter: against a pilot who only laps, the new one gets 0 / 0 / 30 / 55 a minute.

### Swordfish
- **Yash's reply, as reported (2026-12-01): "Keep it for now".** Riposte's new strike text stays in the PR. The PR must say it
  describes today's silence rule and depends on the open Charge question. If the answer differs, change the text
  through `author_riposte_assets.py`. This does not decide the HUD lane or the Mass-Space game.
- **Compiled:** 2 of its 6 C# files, outside Unity (34 of 34 harness tests; a comment changed later). Not compiled:
  `RiposteController.cs`, `GameToastSituation.cs`, `SpearlineController.cs`, `SpearlineController.Record.cs`.
- **Lane:** an older whole-branch check reported a HUD collision, and only the end of its output was read. Checked by
  themselves, 14 of its 16 files did not collide. Not decided.
- **Missing:** Riposte and Spearline edit-mode tests, both generators' `--check`, the Spearline harness and a play test.
- **Wording:** correct Garrett's approval entry ("Your Charge rule was already in the code"). The PR corrects two lines
  of `5f4322f013`'s message. Line 3: "The Swordfish kit plan, from Yash's account of Garrett's direction (2026-12-01)".
  Line 8, add: "Silence was already a fleet rule. Whether it is what the account means is not settled."

### Dolphin
- **Nothing has been compiled, and no test has run on this code**, including its 3 new tests. Do not count the "148 tests
  and 96 races": they ran before this code was written.
- **Lane:** an older whole-branch check reported a HUD collision (3 files). Its 13 files alone had none. Not decided.
- **Missing:** its 3 new tests, the Switchback and Scarab Rally tests, **Switchback flown again at I2, I3 and I4**
  (the 2026-11-13 fun sign-off does not cover this version), crystals inside prisms, and a two-player match.
- **Wording:** Garrett's entry does not mention the re-flight, so the PR must. `82e2056a44`'s message, `SWITCHBACK.md`,
  the plan and the entry credit the slingshot line to Garrett, but its source does not say whose point it is. The plan
  does the same with the omni crystal idea. The Bends card describes today's code and is not a ruling.

### Sparrow (out)
- **Why:** Yash has not confirmed "no new game" for the Sparrow, or whether the later reply "Yes, as proposed" still
  stands. Present neither "no new Mass game" nor its withdrawal as final, or as Yash's choice. Work based on those
  answers needs a review.
- **Compiled:** both game and editor assemblies, outside Unity. The Breakwater harness passed 30 of 30 and four
  generators passed `--check`. Lane check: no collision, before its last files.
- **Missing:** wording fixes on a new head, a new lane check, and edit-mode tests (14 in `BreakwaterBarriersTests`).
  **Open `MinigameSalvo.unity` and its new prefabs and configs at I1-I4 on the merged tree before merging.**
  Also flights and performance.
- **Approval:** entry `4c2aa7` covers the Dog Fight and Salvo team-crystal move. Garrett has not approved it yet. The PR
  adds that the move applies at **I3 and I4**, that `DOGFIGHT.md` changed, and that "five in six" compares volumes (about
  84% of the old spawn volume was outside the yard) and is not a measured crystal count. It also tells Shombith about
  the generator and harness edits.

### Squirrel (out)
- **Why:** Yash has not confirmed Treeline, its one Mass-Space game. Work based on that answer needs a review. Yash and
  Garrett must also choose between its volume-books win rule and PLAN.md's brood rule.
- **Yash's replies:** "Yes, apply them" covers only Treeline's held toast and HUD rows (`84a1ee93f6`) and the HUD
  collision described then. "Yes, rings first" set the work order only. **The 17 Skim Race ring files are not committed
  or in this PR.** Whether to commit them despite the Ecology collision is open. Wait until Yash finishes testing to ask.
- **Lane:** check the committed branch alone. If it collides with Ecology, Yash decides that separately. If not, the
  rings do not hold up this PR. Its last check still showed a HUD collision. Compare any new one with "Yes, apply them",
  and ask Yash about anything new, or if PR #2448 has changed in a way that affects those rows.
- **Compiled:** only `81e16511a1` was type-checked, outside Unity. Never compiled: `84a1ee93f6`, `7265261c52`.
- **Missing:** conflict fixes, `TreelineTests`, `EnumIntegrityTests`, a regenerated `STATUS.md` and
  `maelstrom_tiers.json`, card art, and play tests.
- **Wording:** `JOUST.md`, `TREELINE.md`, `SKIMRACE.md`, the matrix and `13c6c9576e`'s message.

### Tiger Moth (out)
- **Both remaining commits (`a063635c2d` and `2f5794b7b2`) need fixes first.** Do not ship either one alone.
- **Silence:** the plan and `2f5794b7b2`'s message say a dusting silences nobody. The code does not support that: an
  admitted paced hit calls `CombatHitDrain.TryAdmitPetals`, then `VesselSilence.OnPetalsAdmitted` (1 s a petal, 8 s at
  most). `DUSTUP.md` already says it silences. This was read from code, not run; its session checked the dust's container.
  Leave out the question about it, the vessel change based on it, and "4 decisions for Garrett".
- **Waystation and the Time kit stay as they are for now.** As reported, a session chose this first and Yash confirmed it
  later ("Yes, keep them", 2026-12-01, 23:31 IST). It does not decide a cluster change, the redesign (its owner is
  open), or the merge. `WAYSTATION.md` lines 42-43 and `9c76d77441`'s message, both already in `bleeding-edge`, give
  the wrong order. The fix also covers `WAYSTATION.md` 73-75 and its last measuring note, `TIGER_MOTH_KIT.md` and
  entry `d88360`. The proposed wording still needs review.
- **Factual errors already in `bleeding-edge`** (a separate docs fix is drafted and being reviewed; the flight records
  are as its session reported them):
  - "Nobody has flown it" (`DUSTUP.md` 98, `SIROCCO.md` 96, `TAPESTRY.md` 132) is wrong for Dustup. There are seven
    flights from before the petal bank, and in one (I4, 2026-10-28) a rival won at 223.7 s. Its 4-dusting target is
    probable, and it predates the 2026-10-31 shred rule. So 211 s is not the only measurement. Sirocco also has a
    recorded match, below, and Tapestry has a full I1 match from before the Loom that still needs checking.
  - **Sirocco's target.** #2496 cut it from 400 to 60 (105 for two pilots, 150 for three), partly because 400 "was never
    reached in a 200 s 1v1". The source section says 600, and nobody has checked which target was used. A recorded I3
    match (2026-11-16) reached 400 in 210.6 s, but it was not a 1v1 and the AI flew the recorded vessel for part of it.
    That does not show 60 is wrong, but **do not call the cut measured**. The new target is a paper model. Do not
    change it: whether to look at it again is for Yash and Garrett. Places to check: `SIROCCO.md` 75, 107 and 188,
    `author_sirocco_assets.py` 75, entry `d88360`, and `9c76d77441`'s message (correct that one in a later commit).
  - No recorded flight has been found with the petal bank, Loom, flues or new Sirocco target. Only a local copy of the
    records was searched.
- **Checked:** `a063635c2d` compiled outside Unity on older code. `DustTubesTests` passed 13 of 13 outside Unity but do
  not cover its new logging. It has never been compiled with `bleeding-edge`.

### `garrett-arcade-kit-ruling` (out, docs only)
- **No PR until the corrected text has been reviewed.** The name is not proof of a ruling. The current text presents a
  session's reading as Garrett's, drops a "maybe" from the vessel order, states the Sparrow change as fact, and says
  without confirmation that Garrett was asked twelve questions. Its `/approve` entry needs the "maybe" back too. A
  correction is drafted, but not committed. Yash had chosen to merge it after the play test, when its target was
  `Ys-bleeding-edge`.

## The HUD lane

Shombith's `claude/project-thread-jyvyv6` ([#2448](https://github.com/froglet-studio/Cosmic-Shore/pull/2448)) occupies
the in-game HUD and scoreboard lane. It changes only `Scoreboard.cs` and an approval entry, and none of these three
branches changes either. The check also matches names such as `GameToast` and `MiniGameHUD`. It reports a collision
when at least 3 files, or a quarter of the branch's files, match. **This count is a prediction: the check was not run.**

| Branch | Matching files | Expected |
|---|---|---|
| Dolphin | 0 of 13 | no HUD collision |
| Swordfish | 2 of 16 | a heads-up; its unread output may hold other collisions |
| Squirrel | 5 of 72 | still a HUD collision |

The older Dolphin and Swordfish results probably counted three Tiger Moth toast files, now merged through #2496.

## Not in the queue
- `77a8ca63a1` and `4d0fa8ee00` on `Ys-bleeding-edge`: docs only. They still need a PR.
- The parked Manta work. Bug hunt's `9c916e18e0` is on hold, and GitHub could not find that commit, so it may not be pushed.

## A fix that is ready but not applied: failed test runs lose their frame data

Codex found this on [#2495](https://github.com/froglet-studio/Cosmic-Shore/pull/2495#discussion_r4758275981), and the
same code is in `bleeding-edge`. When a `-csMpPlay` run times out, returns to the menu early or cannot hand its hull to
the AI, its result file has no frame rate or worst frame. This code runs only in the editor and development builds. The fix
saves the numbers on every exit. **It has not been compiled or tested**: compile it first, then give it its own small PR.

```diff
--- a/Assets/_Scripts/Controller/Party/MultiplayerAutoPilot.cs
+++ b/Assets/_Scripts/Controller/Party/MultiplayerAutoPilot.cs
@@ -581,14 +581,14 @@
                 }
 
                 _countFrames = false;
-                _result.play = FrameLine();
-                Step($"game ended {Time.realtimeSinceStartup - started:0} s after the turn started; my hull flew {flown:0} u; {_result.play}; {ScoreLine(gameData)}");
+                Step($"game ended {Time.realtimeSinceStartup - started:0} s after the turn started; my hull flew {flown:0} u; {FrameLine()}; {ScoreLine(gameData)}");
                 WriteMarker(EndedSuffix);
                 return null;
             }
             finally
             {
                 _countFrames = false;
+                _result.play = FrameLine();   // on every exit: a run that failed needs its frames most
                 gameData.OnWinnerCalculated.OnRaised -= OnEnded;
             }
         }
```
