# Cleave host freeze and the Swordfish AI's sword search (hand-over, 2026-12-03)

Two pieces of performance work, both merged into `bleeding-edge` on 2026-12-02 and **neither run in Unity**. Start
here when picking either one up again.

| PR | What it does | State |
|---|---|---|
| [#2509](https://github.com/froglet-studio/Cosmic-Shore/pull/2509) | An online editor freeze names the script that held the frame (best-effort) | Merged. Reference compile only. Cause of the freeze **not found** |
| [#2511](https://github.com/froglet-studio/Cosmic-Shore/pull/2511) | The Swordfish AI's sword search costs less on the host | Merged. Reference compile only. **Not measured, test not run** |

## 1. The 9.4 s Cleave freeze (B45 in Cleave)

### What happened
- Caleb's editor host (bleeding-edge `9df939b50c`) froze 9.4 s in Cleave I4 on 2026-12-01, with Yash's editor as
  the guest. The record: `PlayerLoop 9499 ms; Update.ScriptRunBehaviourUpdate 9340 ms`, about 3.3 s into the turn.
- The host also spent 3.8 s in `FixedUpdate.PhysicsFixedUpdate` during the scene load.
- The guest froze in neither. Both are host-side.
- Full write-up: `Docs/PartySystem/BUGS.md`, "B45 in Cleave (2026-12-02)".

### Done
- A one-PC rerun (batchmode editor, Cleave I4, 4 AI seats, offline host, `-nographics`, Profiler on) found **no
  freeze**. The worst gameplay frame was 547 ms, at the countdown's end (`CleaveController.OnCountdownTimerEnded`
  lays the lances, 307 `Instantiate`). Records: `B:\CosmicShoreBuild\runs\cleave_freeze_1202\` on Yash's PC.
- Ruled out by reading: the lances' lay cost, `ArmCageBreakers`, the progress sampler, the shield refile on Frenzy,
  and the LOD restores.
- #2509: `StallFrameMarkers` now records every script's `Update`, `FixedUpdate`, `LateUpdate`, `Start` and trigger
  markers in every online **editor** session, and rescans 3 s after each scene opens. Built players are unchanged.
  Naming the script is best-effort: the line lists only markers that took at least 5% of the stall, and at most the
  top 8 (`StallFrameMarkers.MinShareOfStall`, `TopCount`). A freeze spread thinly across many scripts may still name
  only `Update.ScriptRunBehaviourUpdate`. That is not a sign the instrumentation failed: it means no single script
  owned the frame.

### To do
- Play the next **two-machine Cleave I4** test and read the host's `stallFrame` line in its net record. The rerun
  only had AI pilots, while the online test had two humans, one of them a remote vessel on the host. Until then the
  cause is unknown.
- Not checked yet: the remote (guest) vessel's contacts on the host, and the host human's sword energize in dense
  mass.

### Tests (`Docs/UNITY_VERIFICATION_CHECKLIST.md`, "A freeze in an online editor session names its script")
- [ ] EditMode: `FrameStallWatchTests`, including `ScriptMarkers_AreRecordedOnlyWhenAskedFor`.
- [ ] Host online in the editor and launch any arcade game: the frame rate is unchanged.
- [ ] A frame of 3 s or more records a `stallFrame` mark that names a `<Script>.Update()` when a script held it.
- [ ] The next two-machine Cleave I4 test: if the host freezes, the line names the script that held at least 5% of
  the frame (or names none, if no script did).

## 2. The Swordfish AI's sword search (#2511)

### Why
In the rerun above, `SwordfishSwordAutopilot.Update` cost **45-55 ms a frame** on the host across 4 AIs: 12-19 ms
for each look, and 47-66 ms in frames where three AIs looked. Its `QuerySphere` used the 1.6x "hardened" radius
every time, which fell back to `PrismSpatialIndex.LinearScan`, and the loop then walked most of the arena. This is
not the freeze; it is a separate host cost.

### Done
- `SwordfishSwordAutopilot.Look` (`Assets/_Scripts/Controller/AI/Rhino/SwordfishSwordAutopilot.cs`):
  - searches the 1.6x ring only when the blade can energize **and** pop hardened mass; otherwise it searches the
    reach;
  - tests the domain before it reads a prism's transform;
  - stops at the first prism that settles an energize.
- Same choices as before, by design (performance never changes the design). Two known edges: a prism whose index
  position lags its transform (a mover that skipped `Prism.NotifyPositionChanged`), and exact distance ties, where
  the bucket walk and the linear scan can order prisms differently.
- `Assets/_Scripts/Tests/Editor/SwordfishSwordSearchTests.cs` keeps the old search verbatim (`LookAsBefore`). On
  three seeded prism fields, 400 trials each, it checks that the old and new searches decide the same energize and
  pick the same target. It also requires that every outcome (energize, swing, nothing found) happened more than 10
  times.
- Gates: Unity's Roslyn compiles both assemblies with 0 errors, and a negative control fails.
  `check_perf_design`, `check_conditional_compilation` and `check_console_logging` are OK. An approval is queued
  for Garrett (`Docs/Approvals/Garrett/2026-12-02-its-target-search-costs-less-on-the-host-0746c5.json`).

### Why it is not measured
The coordinator gave one Unity slot on this PC on 2026-12-02. The memory guard (stop below 6 GB free commit) ended
both Unity launches during the Burst compile, and the coordinator closed the slot. A retry needs **about 20 GB free
commit at the start**. One Unity run at a time on this machine, and only with the coordinator's or Yash's go.

### To do
- Run the test, then the timing, in the order below.

### Tests (`Docs/UNITY_VERIFICATION_CHECKLIST.md`, "The Swordfish AI's sword search costs less on the host")
- [ ] EditMode: `SwordfishSwordSearchTests` passes. This is the cheapest check: Test Runner, EditMode, no Play.
- [ ] Negative control: in `Look`, replace `wantHardened ? reach * hardenedSearchMultiple : reach` with `reach`. The
  test must fail. Revert.
- [ ] Cleave I4, AI only, 4 AIs, offline host: `SwordfishSwordAutopilot.Update` per frame before (the numbers above)
  and after. Compare means, not spikes.
- [ ] Fly a Swordfish match against AI Swordfish: they still swing at hostile mass, combo, and energize in crowds
  and near hardened mass.

### The timing kit (on Yash's PC, outside the repo)
`B:\CosmicShoreBuild\runs\sword_search_1202\kit\`:
- `sword_run.ps1` runs the whole check in one slot on a separate worktree, in this order:
  1. preflight (free commit, disk, no other Unity);
  2. before (the shipped search);
  3. new code and tests (must pass);
  4. after;
  5. broken code and tests (must fail);
  6. an exact restore and a verify of head, status, stash list and file hashes.

  It needs `-projectPath` on every launch and graphics on (no `-nographics`). `$Wt` must be a worktree on code
  from **before** #2511, because step 2 checks for the old search.
- `ZZLongFrameProbe.cs` is an editor-only probe, copied in for the run and removed afterwards. It writes
  `sword_frames.csv` and a mean/p50/p95/p99 line to `probe.log`.
- `ZZCleaveI4SmokeConfig.asset` is the `ModeSmokeLauncher` config (Cleave I4, x1, 4 AI seats).
- The last run's log is `B:\CosmicShoreBuild\runs\sword_search_1202\run.txt`. The worktree was restored and
  verified identical. The 0-byte `Temp\UnityLockfile` that the killed Unity left there was left alone.

Since #2511 is merged, `bleeding-edge` already has the new search. To time "before", check out `9df939b50c` or any
commit before the #2511 merge.
