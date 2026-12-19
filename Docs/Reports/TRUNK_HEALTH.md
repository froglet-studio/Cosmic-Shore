# Trunk health: every time bleeding-edge went red

The team's history of red trunks. A red trunk is a red **Bleeding-edge guard** run on `bleeding-edge`
(`.github/workflows/bleeding-edge-guard.yml`). Kept by `/trunk-doctor` (`.claude/skills/trunk-doctor/SKILL.md` §7):
each incident gets a row when it is repaired.

**How to read it.** "Went red" is the first red run of a streak, and "Back green" the first green run after it.
Cancelled runs (a newer push superseded them) carry no verdict and are skipped, unlike the guard's report job before
2026-11-12. "First red push" is the PR (or the commit, for a direct push) of the first red run. "Pushed by" is whoever
pushed or merged it, which is not always the author: `trunk_doctor.py diagnose --run <id>` names both. "Pushes while
red" counts every push after the first red one until green. "Cause" is the failure class and finding of the first
red run, plus the last red run's when the cause changed inside the streak.

**How to refresh it.** `python3 .claude/skills/trunk-doctor/trunk_doctor.py history --pages 9 --diagnose` prints the
measured table below from the GitHub API. Copy new rows, then add the fix by hand in the Incidents section. Logs older
than 90 days are gone, so an old row keeps its cause only if it was recorded here in time.

## Summary (measured 2026-11-12, 779 guard runs, 2026-08-07 to 2026-11-12)

- **17 red streaks**, **245 pushes landed while the trunk was red**: 14 per streak on average, 71 in the worst.
- **Most of the red time came from five streaks**: 10-19 (6d 10h, 71 pushes), 10-08 (5d 6h, 39), 10-28 (3d 23h, 48),
  11-09 (still red at 2d 17h, 31) and 09-29 (2d 7h, 6). In each, more work merged on top instead of the trunk being
  fixed first.
- **By class**, counting the first red run: compile 7 (all before the Unity runner was removed on 2026-10-13),
  infra 4 (licence, runner lost), generator 3, static 2, and 1 whose log has expired. Since 10-13 the guard can only see static and generator
  failures (`Docs/BUILD_AND_DELIVERY.md` 10.1).
- **The tracking issue cannot be trusted as a signal.** Until 2026-11-12 the report job closed it on a cancelled run
  ("Recovered ... verified clean") while the trunk was red: #1867, #1872, #1889 and #1897. Fixed in the guard by the
  `/trunk-doctor` PR.

## Measured history

Output of `trunk_doctor.py history --pages 9 --diagnose`, 2026-11-12 16:50 UTC:

| Went red (UTC) | Back green | Red for | First red push | Pushed by | Pushes while red | Cause |
|---|---|---|---|---|---|---|
| 2026-08-08 02:26 | 2026-08-08 17:04 | 14h 38m | 77abf38d0b | Shombith (Shombith03) | 3 | log expired (GitHub keeps 90 days) |
| 2026-08-17 22:43 | 2026-08-18 14:13 | 15h 30m | #740 | Garrett (gradies) | 8 | compile: CS0104 VesselAbilityRowWirer.cs:176; CS0104 VesselAbilityRowWirer.cs:211 |
| 2026-08-25 03:41 | 2026-08-25 09:36 | 5h 55m | #786 | Garrett (gradies) | 6 | infra: runner lost |
| 2026-09-02 00:35 | 2026-09-02 01:08 | 0h 32m | e44a21a22f | Shombith (Shombith03) | 3 | compile: CS0246 DailyChallengeSystem.cs:30, :161, :29 (#826); at the end: compile: CS0103 EndConditionOverridesSO.cs:166; CS0117 ArcadeGameConfigureModal.cs:2416 (#829) |
| 2026-09-07 16:15 | 2026-09-07 17:19 | 1h 3m | #837 | Garrett (gradies) | 1 | compile: CS0535 SparrowCombatTierTests.cs:504 |
| 2026-09-11 04:01 | 2026-09-11 16:38 | 12h 37m | 5b5c7e5015 | Shombith (Shombith03) | 1 | infra: runner lost; at the end: compile: CS7036 MultiplayerMiniGameControllerBase.cs:423, :502 |
| 2026-09-11 20:59 | 2026-09-11 21:05 | 0h 6m | 97698d7956 | Shombith (Shombith03) | 1 | compile: CS0176 ArcadeLobbyList.cs:591 (#870) |
| 2026-09-12 22:11 | 2026-09-12 22:41 | 0h 30m | c3f99d26ed | Shombith (Shombith03) | 0 | compile: CS0246 ProfileModal.cs:359 (#878) |
| 2026-09-29 15:48 | 2026-10-01 23:09 | 2d 7h 21m | #931 | Garrett (gradies) | 6 | static: check_console_logging.py: Assets/_Scripts/Utility/AITraining/Runner/TrainingSessionRunner.cs:710 |
| 2026-10-04 20:59 | 2026-10-05 16:07 | 19h 7m | #951 | Yash (YsKhan61) | 5 | compile: compile errors (not printed in the job log) |
| 2026-10-06 12:58 | 2026-10-06 15:31 | 2h 33m | #965 | Garrett (gradies) | 0 | compile: compile errors (not printed in the job log) |
| 2026-10-06 17:31 | 2026-10-08 03:58 | 1d 10h 27m | 5ec67afe0d | aradia1 | 22 | infra: licence |
| 2026-10-08 07:41 | 2026-10-13 13:58 | 5d 6h 17m | #1011 | Garrett (gradies) | 39 | infra: licence (#1025, reported as "did not compile"); at the end: static: validate_project.py: Port/tests/CosmicShore.Tests/ShaderGraphCompilerTests.cs:178; Port/src/CosmicShore.Content/Shaders/ShaderGraphAsset.cs:68 (#1037) |
| 2026-10-19 13:47 | 2026-10-25 23:47 | 6d 9h 59m | #1153 | Shombith (Shombith03) | 71 | static: the validators' self-tests: "FAIL the shipped Joust drift is rejected" (check_hud_onscreen.py) |
| 2026-10-28 23:28 | 2026-11-01 22:15 | 3d 22h 46m | #1630 | Yash (YsKhan61) | 48 | generator: author_meerkat_assets.py (drift); at the end: author_regatta_assets.py (drift) (#1631, #1681; Docs/Reports/CI.md) |
| 2026-11-06 19:28 | 2026-11-06 19:55 | 0h 27m | #1766 | Shombith (Shombith03) | 0 | generator: author_payload_assets.py (drift); author_thresher_assets.py (drift) (#1767) |
| 2026-11-09 23:38 | still red | 2d 17h 1m | #1863 | Shombith (Shombith03) | 31 | generator: author_flatline_assets.py (crash: numpy missing); at the end: + author_corona_assets.py, author_shatterplane_assets.py (crash: numpy missing) (#1867, #1872, #1889, #1897) |
| 2026-11-21 12:19 | still red | 1d 16h | #2309 | Shombith (Shombith03) | 8 | infra, misclassified static: the Unity licence never activates (sign-in only; licensing 404 "com.unity.editor.headless was not found", the account has no headless entitlement), and the "Compile with Unity" step ran under GitHub's implicit `bash -e`, so it failed the job before the reference-compile fallback (which passed, exit 0, from run 1145) could stand in. Fix forward on `claude/charming-fermi-0l7h1x`: explicit `set +e`, fail only when the exit is not a licence failure. The licence itself still needs a UNITY_LICENSE (.ulf) or UNITY_SERIAL in the unity-ci environment (#2311) |
| 2026-12-17 16:41 | 2026-12-18 (re-run) | ~1d | #2953 | Shombith (Shombith03) | 0 | infra, not #2953's code (it touched only atlas-ping.yml and code_atlas.py): Static validation and Unity compile passed; the Report status job failed on "API rate limit exceeded for installation" (HTTP 403) while writing the issue. Fix: re-ran the failed job (run 50104089806). The Amoebius parity CI red on the same commit is a separate workflow; it passes on branches built on it. |
| 2026-12-19 16:12 | 2026-12-19 16:30 (re-run) | 0h 18m | #2978 | Yash (YsKhan61) | 1 (#2981) | infra, not #2978's or #2981's code: Static validation passed on both pushes (runs 2544 and 2546); the Report status job failed twice (16:17 and 16:22) on "API rate limit exceeded for installation" (HTTP 403) while writing the tracking issue. The `checklist` job of pull request #2973 failed on the same refusal at 16:20. Fix: re-ran the failed job of run 2546 once (run 50510178522, green on attempt 2). The same failure as 2026-12-17: a second time in three days, so it is a finding for tooling (the installation's hourly API budget runs out), not something to keep re-running. |

## Incidents

One entry per incident `/trunk-doctor` handled, newest first. Shape: went red, cause, introduced by, red for, fix,
pushes while red, notes.

### 2026-12-10 18:04 UTC: the Stoat check still pins the stone sizes #2719 shrank

- **Went red:** guard run 48611772347 (run 1841) on `18e2df615d` (#2718, docs and a model constant only). The cause
  was the push before it, #2719 (`claude/stoat-smaller-stones`, Yash), whose own run was cancelled by #2718's push.
  Last green: run 1837, `7454ee78e0`.
- **Cause (class: generator):** `author_stoat_assets.py --check`: "the Mass row 'stoneScalePerPetal: 0.5' / 'stoneScaleMax:
  8' is missing or changed". #2719 shrank the stone to 70% (0.305, 5.6) on purpose and did not update the pinned rows.
  Passes on `7454ee78e`, fails on `ad329791fc`.
- **Fix:** fix forward (Caleb, 2026-12-10): the pinned rows and the negative control read the new values. 120 generators
  OK. Tracking issue: #2720.

### 2026-12-09 19:47 UTC: the Stoat feel pass moves Regatta's modelled spread past 6.1x

- **Went red:** guard run 48389967694 (run 1822) on `e92d9ab7c6`, #2707 (`claude/stoat-feel-pass`) by Yash, merged by
  Yash. Last green: run 1816, `85e9ac404e`. Two more pushes (Garrett, #2706 and #2714) landed on the red trunk.
- **Cause (class: generator):** `author_regatta_assets.py --check`: "tuned lap-time spread exceeds 6.1x" at I1 7.93x,
  I2 7.30x, I3 6.72x, I4 6.64x. #2707 lowered the Stoat's cruise (48 -> 42) and `catchWarpShare` (1.15 -> 0.8), both
  read by `regatta_balance.py`'s `stoat_model`, so its modelled Time-10 race went to 141-172 s against the Rhino's
  17.8-25.9 s. The change was right for the vessel; the Regatta model had no rung that reached it. Passes on
  `e92d9ab7c^1`, fails on `e92d9ab7c`.
- **Fix:** fix forward (Caleb, 2026-12-10): the Stoat held out of `regatta_balance.py`'s field while it is judge-only
  (`PULLED_FROM_MODEL`), no Stoat file touched. It has been off Regatta's card since 2026-11-17, so no seat changed.
  `--check` green, 120 generators OK. Yash's #2710 had already fixed it at the vessel (guard green at 17:18, run
  1837), so the Stoat went back into the model the same day: `REGATTA_BALANCE_PLAN.md`, "The Stoat in the model".
- **Tracking issue:** #2709.

### 2026-12-01 17:40 UTC: the Glasshouse check compares a line the Gyroid fix rewrote

- **Went red:** guard run 46705081913 on `6423177d83` (#2496). Static validation failed at 17:40:21. A newer push then
  cancelled the run, so it has no verdict and the measured table has no row for it. Last green: `33e67613bd`.
- **It was red before the merge.** #2496's own Static validation (run 46703803459) failed at 17:32:39, and it was merged
  at 17:36:14. The `/ship` gates had not been run on that commit.
- **Cause (class: generator):** `author_glasshouse_assets.py --check` said "Flora.SpawnOffspring no longer plants a
  child in its parent's domain". The code still does. `cdafa38aa8` changed `inherit: _variantPick` to
  `inherit: OffspringVariantPick`, and the check compares the whole line. Both logs show only this error, and on
  `6423177d83` every later Static validation step passed.
- **Fix:** #2498 (`455789392b`). The check expects the new line and also requires the default variant to be the plant's
  own. Its Static validation passed at 17:43:57 (116 generator checks, 0 errors), 50 seconds after it was merged at
  17:43:07 as `cc9d654828`. The guard on that commit (run 46706414484) passed at 17:59:43.
- **Not a Unity compile.** On `6423177d83`, the Unity compile was cancelled with no result. On `cc9d654828`, the licence
  did not activate in four attempts, so the 2026-11-21 fallback below ran the reference compile on player code only:
  0 errors in project code and 4 missing-type errors it could not verify. `Unity.Cinemachine`,
  `Unity.InputSystem.ForUI` and `Unity.RenderPipelines.Universal.2D.Runtime` did not compile there, so the game code
  was compiled without them. It compiled no editor code and ran no edit-mode tests. `33e67613bd` used the same fallback.
- **Watch for:** `trunk_doctor.py --gate` skips cancelled and unfinished runs, so it can say GREEN for an older commit.
  Check that the commit it names is the tip.

### 2026-11-21 12:32 UTC: the first hosted Unity compile cannot activate a licence

- **Went red:** run 44903288768, `9ea0a6396`, #2309 (`launch-check`: every open launch PR, #1695's hosted compile among
  them), merged with Shombith's go. Last green: `8289353c07`.
- **Cause (class: infra, licence):** the `unity-ci` environment holds only `UNITY_EMAIL` and `UNITY_PASSWORD`, and that
  account has no headless editor entitlement (`'com.unity.editor.headless' was not found`, four attempts). The compile
  never ran, so nothing about the code was learned. Before #1695 the job was skipped, so this was the first try.
- **Fix:** Shombith chose a fallback (2026-11-21): when activation fails, the guard runs the reference compile
  (`Tools/Build/unity_refcompile`) and says it was not a Unity compile. A serial or a `.ulf` in `unity-ci` turns the
  real compile on with no further change.
- **Tracking issue:** #2311.

### 2026-11-09 23:38 UTC: three generators crash on the runner (numpy missing)

- **Went red:** run 764, `7d3ad2790d`, #1863 (`claude/great-rubin-rur3xs`, the Flatline mode), merged by Shombith.
  Last green: run 763, `1243255b1a`, 2026-11-09 23:19.
- **Cause (class: generator, crash):** `author_flatline_assets.py --check` imports `flatline_budget.py`, which imports
  numpy (`Tools/Build/flatline_budget.py:29`) to mirror the C# in float32. The GitHub-hosted image ships PyYAML but no
  numpy, so the check died with `ModuleNotFoundError: No module named 'numpy'`. Nothing had drifted. Two more
  generators broke the same way behind it, invisible because the trunk was already red:
  - `author_corona_assets.py` (`corona_budget.py:23`), first red in run 769, #1874 (`claude/amazing-goldberg-7zn80e`,
    Corona);
  - `author_shatterplane_assets.py` (`shatterplane_budget.py:31`), first red in run 774, #1883
    (`claude/fervent-edison-ol600q`, Shatterplane).
  All three named by `trunk_doctor.py diagnose --run 43257273901`.
- **Why nobody noticed:** every developer's Python has numpy, so `gates.sh` passed locally. The tracking issue was
  closed four times by cancelled runs (#1867 at 00:24 on 11-10, #1872, #1889, #1897 at 16:29 on 11-12), so it read
  as "fixed" while the trunk was still red.
- **Pushes while red:** 31 (to 2026-11-12 16:28): Shombith 19, Garrett 11, Caleb 1.
- **Fix (forward, small and certain):** `Tools/CI/requirements-checks.txt` (`numpy>=2,<3`; numpy 2's float32
  promotion is what the committed layouts verify on). The guard's validate job, its autofix prompt and
  `unity-ci.yml`'s static job install it before the checks. Reproduced with a Python that has PyYAML and no numpy (all
  three RED); passes with a fresh wheel-only numpy installed from that file (`--check: OK`, 46, 48 and 50 files). No
  generator was skipped or loosened. Second fix in the same PR: the report job no longer treats a cancelled run as a
  recovery. Both land with the `/trunk-doctor` PR.
- **A fourth finding, hidden behind the first (found 2026-11-13, 56 pushes in):** `author_kelpwood_assets.py --check`
  went red in run 813 (2026-11-13 00:40), introduced by froglet-studio/Cosmic-Shore#1934 (`claude/angler-kit`,
  merged by Garrett). The Angler's bite cooldown became element-scaled (`config.BiteCooldownFor(_status)` in place of
  `config.LockBiteCooldown`), and Kelpwood's load-bearing-assumption check matched the old call literally. Kelpwood
  reads no cooldown, only that a bite is still admitted as a Strike through `TryAdmit`, which still holds. Fix
  forward on the same PR: the needle names the new call. Reproduced red (`VALIDATION FAILED`), then `--check: OK, 60
  file(s) match`; a wrong needle still fails (exit 1). Nobody saw it because the trunk had been red for three days.
- **Red for:** still red at the time of writing. Update this line with the green run once the repair merges
  (`trunk_doctor.py` §5).
