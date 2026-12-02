# Performance test plan for `bleeding-edge` (2026-12-01)

**Status: written, not run.** Nothing starts until Yash says so and the sync session gives a machine slot.
Yash asked for it: "we will test the performance of bleeding-edge well enough, to match our requirements of fps and
memory etc."

## 1. The requirements, as numbers

"Written" means a doc already says it. "**Proposed**" means no doc has a number, so Yash confirms or changes it. Until
he does, a proposed number is reported but does not fail the run.

| What | Number | Status and source |
|---|---|---|
| PC frame rate | 60 fps: a 16.7 ms frame in a development build on the reference PC | Written: `Docs/PERFORMANCE_OPTIMIZATION.md` §3.1 |
| PC worst frame | no frame over 50 ms in steady play | Written: same place |
| PC planned average | 14 ms or less | Written: same doc, §4.7 rule 1 (a planning figure, not a limit) |
| Which scenes | Menu (Garland) is S1 and Wildlife Liberation is S5. No Time race is on the confirmed list of six | Written: §3.1. Using Skim Race as the Time race is **proposed** |
| Phone frame rate | mobile tiers are noted as 30 fps; 100,000 prisms at 60+ fps is the long-term aim | Written: `Docs/LAUNCH/READINESS.md` line 209; `PERFORMANCE_OPTIMIZATION.md` §3.6. No minimum phone is chosen (`PLATFORM_UNIFICATION.md`, open decision 1). **Proposed** for the M36: mean 50 fps or more (it measured 52 on 2026-11-15) |
| Phone worst frame | none | **Proposed**: no frame over 120 ms after the first 10 s. The 11-15 bench already had one-off 280 ms (menu) and 450 ms (Skim Race) frames, so today's build may fail this |
| PC memory, limit | none. `MEMORY_AUDIT.md` has editor readings only and says not to quote them as the game's | **Proposed**: none yet. This run records the first build numbers, then Yash picks one |
| PC memory, growth | none. `MEMORY_AUDIT.md` says to look for "a climb that does not come back down" | **Proposed**: `reservedMB` in the menu at 20 min is at most 10% above its value at 4 min. After the twelve Skim Race runs and their returns, the menu is at most 10% above its 4 min value |
| Phone memory | none. READINESS blocker 23 is still open | **Proposed**: measure before setting one |
| Load into a game, PC | none | **Proposed**: 10 s or less in total, worst frame 1.0 s or less. The 11-21 bench took 7.3 to 8.9 s, worst frame 0.7 to 1.7 s |
| Return to the menu, PC | none | **Proposed**: 10 s or less in total, worst frame 3.5 s or less. On 11-22 every mode's worst frame was 1.7 to 3.3 s. Bloomrush's return took 10.9 to 11.2 s with the plant-limb fix, so it would fail today. The bench runner itself made these returns slower |
| Multiplayer freeze | none. A freeze over about 10 s made Relay drop a player (2026-11-26 report) | **Proposed**: fail on any frame of 5 s or more. Four-player Bloomrush has had 3.0 to 3.8 s frames |
| Crashes, including on quit | none | **Proposed**: zero |

**Reference PC.** The docs never name it. Yash's PC has been used for these benches: RTX 4070 Ti, 32 GB RAM, 1920x1080. The
notes disagree on the CPU (11-20 says 12 cores; 12-01 says i7-8700K, 6 cores and 12 threads), so use what `diag` records.

## 2. The build

- **Commit:** the tip of `origin/bleeding-edge` when the build starts. Write its full id in every result. On 2026-12-01
  at 23:41 IST it was `cc9d654828` (after #2496 and #2498; #2495 is no longer needed). CI compiled it only with the
  reference compile, not Unity (`TRUNK_HEALTH.md`, 2026-12-01).
- **Type:** Windows x64 IL2CPP development build (`BuildWindowsDevelopment`), in `A:\CosmicShoreBuild\worktree`. The
  pipeline's comment says `-il2cppRelease` no longer changes anything; check the log for a Release compiler
  configuration. A Debug one made the 11-26 multiplayer runs fail. Never use `-useMono` for frame times.
- **Script debugging:** §4.7 asks for it OFF, but the pipeline's development build turns it ON (`AllowDebugging`),
  which makes a build read slower by an unknown amount. The switch to turn it off (`test_build_flags.patch`) is not
  merged. So with today's pipeline **a pass is trustworthy; a miss is only "to confirm"** on a build with it off.
- **Output:** `B:\CosmicShoreBuild\out\win_be_<commit>`. At 22:30 IST on 12-01, A: had 24 GB free (under the 30 GB
  rule) and B: had 170 GB.
- **The build counts only if** the log says `[Build] Succeeded` and `GameAssembly.dll` is new.

## 3. The runs

One at a time, editor closed, no other build or test. PC plugged in, High Performance power plan, 1920x1080, game
window focused, `fps uncap` in the HUD console (F7). Save the console log of every run.

| # | Run | What a person or tool does | Recorded by |
|---|---|---|---|
| R1 | **Menu over time.** Three launches of 5 min, then one of 20 min | Person types `diag R1-<n> 15` at 4 min, and in the long launch also at 10 and 20 min. In the long launch, then one `capture R1-long 15` | `diag`, `capture` |
| R2 | **Time race.** Skim Race at I1 to I4, three times each, with the menu between races. Launched with `-csmloadinsights`, AI in the other seats | Person starts each race and types `diag R2-I<n>-<k> 15` at once. Keep it only if all 15 s fell inside the race (an all-AI four-player Skim Race ended in 19 s). Save one `capture` per intensity. After the last return, take `diag R2-menu-after 15` | `diag`, `capture`, Load Insights |
| R3 | **Four-player matches.** Skim Race, Breakwater, Switchback, Spearline, Bloomrush, 2v2, whole games, four players on this PC | The `mp_auto.py` command below, once per mode, then the quit check (section 4) | Harness result files, `play` (fps, worst frame, frames over 100 ms), `ugs` totals, one log per player |
| R4 | **The worst known scene.** Wildlife Liberation (S5) at I1, three runs | Person types `diag R4-<k> 15` at 3 min and saves one `capture` | `diag`, `capture` |
| R5 | **Phone**, only if Yash wants it | Needs an Android build and the bench runner, which is not on `bleeding-edge` | Own slot and plan; not in the time below |

R3, with `<Mode>` and `<commit>` filled in (a timeout of 600 s; the slowest match on 12-01 took 303 s):

```powershell
py Tools/Build/mp_auto.py run --player "B:\CosmicShoreBuild\out\win_be_<commit>\CosmicShore.exe" --players 4 --teams 1201 --timeout 600 --out "B:\CosmicShoreBuild\runs\be_<commit>\R3_<Mode>" --extra "-csMpLaunch <Mode> -csMpPlay -csMpPartyLog -csmloadinsights"
```

**What these instruments cannot do:**
- `PerfAutoCapture` runs in the editor only, so it records nothing in a build. Type `diag` or `capture` instead.
- A build's capture has no Profiler Hierarchy, and `prof` is editor-only. If a run misses its target, attach the
  editor's Profiler in a later, separate run and export with **FrogletTools ▸ Performance ▸ Export Profiler Frames to JSON**.
- `-csmbench` samples only the launch scene (3 s warm-up, 10 s sample), so it cannot do R1 to R4.
- The runner that can play every mode unattended (`claude/pc-bench-1120`) now conflicts with `bleeding-edge` in
  `CosmicShoreBuildPipeline.cs`. This plan doesn't use it. Fixing it would let R2 and R4 run without a person.
- R3 has four players sharing one PC, so its frame rate is only for comparing with the same test on another build,
  never for judging 60 fps. The frame counts cover play only: check the player logs and Load Insights for load and
  return freezes.

## 4. The quit crash

**What is known (2026-12-01).** Windows logged 24 `CosmicShore.exe` crashes: six groups of four, every one in
`UnityPlayer.dll` at offset `0xc2dec9` with code `0xc0000005`. The times are 05:40, 05:49, 05:55, 20:34, 20:39 and
20:45-20:46. The three evening groups match Breakwater, Switchback and Spearline, and Skim Race that evening had none.
The sync session matched the morning groups to harness runs too. One of them used `win_lavabe1127`, an older
`bleeding-edge` build, so this says nothing about today's `bleeding-edge`. In its record, every player that crashed had
already logged its result: read it as "passed, crashed on exit", not a clean pass. The cause is not known.

**A harness PASS does not rule it out.** `mp_auto.py` prints PASS from the result file and ignores the exit code when that
file says OK. All 16 players in that evening's four games got PASS, and 12 of them crashed.

**The check:** note the time before each R3 match (and before R1, R2 and R4), then run this after the players close:

```powershell
Get-WinEvent -FilterHashtable @{LogName='Application'; ProviderName='Application Error'; StartTime=(Get-Date '<start time>')} -ErrorAction SilentlyContinue | Where-Object { $_.Message -match 'CosmicShore.exe' } | Select-Object TimeCreated, Message | Format-List
```

- Any new entry fails the crash check, whatever the harness says. Write down the module, offset, mode and player count.
- Copy new dumps from `%LOCALAPPDATA%\CrashDumps` after each match. The folder had 10 dumps of about 172 MB while the
  log had 24 crashes, so the folder does not keep them all.
- Five four-player matches give 20 quits. If the crash appears, it is an open fault, not a new regression, unless a
  build from before this PR passes the same matches. Compare the two builds before blaming a commit.

## 5. Pass or fail

1. **Valid run first.** Run `py Tools/Build/perf_capture_report.py <capture.json>` on each `capture` file. Discard a run
   with an fps cap or vsync, an unfocused window, or a machine suspect such as low RAM. Expect script debugging in this
   build; treat a miss as in section 2.
2. **Frame time (R1, R2, R4).** Use the median of the three `diag` runs. If they differ by more than about 10%, find out
   why before quoting a number. Pass: p50 at or under 16.7 ms and no frame over 50 ms in steady play. Also give p95, p99,
   CPU busy and GPU ms. Any miss is "to confirm" until a build with script debugging off repeats it.
3. **Memory.** `diag` gives `allocMB`, `reservedMB` and the machine block's `processRamMB`. Report all three. The growth
   limits in section 1 use `reservedMB` and are proposals until confirmed.
4. **Load and return.** Use Load Insights for total time and worst frame. The limits are proposals.
5. **Four-player.** All players PASS, final scores match on all four, no frame of 5 s or more (proposed), and nobody
   drops. Report every 429 from `ugs`.
6. **Crashes.** None, checked as in section 4 (a proposed limit).

**Old numbers for comparison only, not limits** (RTX 4070 Ti, I1, all AI, 30 s or less per mode):
- 2026-11-20, `Ys-bleeding-edge` `7788ad036d`, editor in Play for part of it: menu 79.3 fps (worst frame 46.7 ms),
  Skim Race 89.8 fps (worst 32.3 ms), Wildlife Liberation 21.0 fps.
- 2026-11-22, `97aab2a6a7`, editor closed: Wildlife Liberation 43.7 fps. Sirocco (17.2), Rampage (23.8), Fulmen (24.9),
  Bends (25.1), Depth Charge (25.3) and Woodpecker (25.3) were under 30 fps.

So **Wildlife Liberation is likely to miss 60 fps**, and a pass on R1 to R4 will not mean every mode passes. Testing
all modes needs the runner above. A miss is reported with its numbers. Fixing it by giving players less (fewer prisms,
creatures or trails) needs Yash's yes first (the LOCKED design rule).

To say whether `bleeding-edge` got better or worse, build an older commit the same way and repeat R1 to R4. That means a
second build and a second set of runs. The sync session runs the daily compare of `Ys-bleeding-edge` against
`bleeding-edge`, so this plan does not repeat it.

## 6. Time, disk and memory

| Step | Estimate |
|---|---|
| Build | 47 to 56 min when code has changed (measured over 16 builds). Success needs to be checked, not assumed |
| R1 | about 40 min (three 5 min launches, one 20 min, and starting up) |
| R2 | about 45 min (12 races, loads and returns; not measured) |
| R3 | about 30 min (that evening's four games ran 112 to 303 s; Bloomrush is a guess, and so are the checks) |
| R4 | about 20 min |
| **Total** | **about 3 to 3.5 hours**, plus about 15 min to read the results. A second build to compare adds about the same again |

- **Disk:** 8.4 to 8.8 GB for the build. Allow 15 GB on B: for it, the logs, captures and crash dumps (each about 172 MB).
  Never delete old builds without asking.
- **Memory:** do not start the build below 26 GB of free commit (the sync session's number). At about 22:50 IST on
  12-01 it was 15.9 GB of 50.7, **so the build could not start then**. What four players need together has not been
  measured: note free commit before and during R3, and stop if Windows reports low virtual memory (System log, event 26).

## 7. Where the results go

**The results go in the repo, so the whole team can read them** (Yash, 2026-12-01). After each run, add a report,
`Docs/Reports/BLEEDING_EDGE_PERF_RESULTS_<date>.md`. It gives the full commit, build settings, PC, start and end times,
every number, every error and crash (with module and offset), and what was not tested. Commit the small evidence files
beside it: `diag` and `capture` JSON, Load Insights reports, and the harness verdicts and result JSON. **The repo is
public:** remove account names, player ids, tokens and personal paths from every file first. Push after each run, and
add a dated row to `Docs/PERFORMANCE_OPTIMIZATION.md` §1.

The game and its tools write to disk while they run, and some output cannot go in git: builds (8.4 to 8.8 GB), crash
dumps (about 172 MB each) and large logs. These stay on the test PC as temporary output and are never the only record.
The report has the facts read from them. If someone needs a dump or full log, ask Yash where to share it. Never delete
old builds without asking.

## 8. What Yash decides

1. Each **proposed** number in section 1, above all memory, load and return times, and the phone.
2. Whether script debugging stays on (today's pipeline) or Shombith's queue gets the patch first. Recommended: run on
   today's pipeline and build again with debugging off only if something misses.
3. Whether Wildlife Liberation (R4) blocks a pass, given that it is expected to miss. Recommended: report it, but do not
   let it block.
4. When the machine is free for it.
