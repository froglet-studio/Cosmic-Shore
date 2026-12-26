# Phone bench: unattended, simulation first, then the phone

**Reference phone: Samsung Galaxy Z Fold 8** (Garrett, 2026-12-09). Performance work is ranked by milliseconds saved on
THIS phone's frame (the reorient of 2026-12-09). **Garrett's only step is plugging the phone into Gbox.** No play
testing is asked of him until a fix has passed the simulation and then the hardware bench (Garrett, 2026-12-10: "i
should be able to plug my phone in and you just run the test with no playtesting needed on my part").

## 1. The order (a fix reaches a person only after both passes)

1. **Simulation pass** (no phone): the SAME job, step by step, in the Unity editor on Gbox
   (`PhoneBenchSimLauncher`, Android build target, the build worktree). A step that faults, hangs or never reaches its
   capture here never goes to the phone. Not a GPU model of the Fold 8: it proves the run is sound and gives a
   desktop number; the phone/simulation ratio of each step is recorded so the simulation can predict the phone better
   over time.
2. **Hardware pass** (phone plugged in): install the development APK, run each step unattended, pull the results.
3. **Play testing**: only for fixes that passed both, and only when a person wants to judge the feel.

## 2. What runs by itself

`Tools/Perf/phone_bench/phone_bench.py watch` runs as a scheduled task on Gbox, **only at night, 02:00-08:00**,
sharing the PC with the video job by turns (section 6). For each `queued` item of
`Tools/Perf/phone_bench/queue.json` it builds the APK if none exists (`androidbuild.ps1`, no Discord post), runs the
simulation as soon as the item is queued, and when a phone appears in `adb devices` runs the hardware pass, writes
`Logs/PhoneBench/<item>/REPORT.md` (frame budget per step plus every A/B in the batch, simulation beside phone) and
carries captures, A/Bs and step results to `bugledger-android/gradi` (`android_logs_report.py ingest`).

On the phone, `PhoneBenchRunner` (development builds only) reads `phone_bench_job.json` that the PC pushed to the app's
files folder, deletes it, boots past the first-run gates unattended (the per-mode smoke's answer: the privacy overlay
closed unanswered, the username step skipped), runs ONE step and quits. One launch per step, so a crash costs a step.
A step is the menu world (S2) or one arcade mode launched through the real launch pipeline with the AI on every seat,
then a `capture`, then the step's A/Bs (`ab`, paired and counterbalanced, ecology frozen).

One-time phone setup (already true on a development phone): Developer options on, USB debugging on, the PC's key
accepted once, no PIN on the lock screen while benching (or unlock it before plugging in).

## 3. Batches: many fixes per run, and past wins re-checked

- **Fixes with a run-time switch** go into one step as one A/B each: `benchflag <name> off | on`
  (`BenchFlags`, a table of shipped static switches; "on" is the shipped state). Today: `spindle-lod` (never
  measured), `membrane-cull` (W6), `soliton-skip` (W7). A new fix that keeps a static switch adds one row there, and
  one `ab` line to the job.
- **Shader wins** (W1-W4 and new ones) run as a `device-bench` item: `ProvenWinDeviceBenchBuilder` compiles every
  spec pair of the batch into one APK and `ProvenWinDeviceBench` runs them all on the phone GPU, with their null
  controls.
- **Fixes without a switch** (W5's Awake change, any branch) run as `build` items: one APK per branch against a
  baseline item on `bleeding-edge`, same job.

## 4. The job

`Tools/Perf/phone_bench/fold8_default.json`: S2 Lattice (8 min, then the batch of A/Bs), Skim Race I2, S5 Wildlife
Liberation, Switchback I2; budget p95 frame <= 20 ms against a 60 fps target. Edit the job or add items to the queue;
never ask a person to play a scenario for a number.

`Tools/Perf/phone_bench/fold8_gpu_settings.json` reads the four GPU settings of the 2026-12-24 sweep (its Action 2) in
one grown S2 world: as shipped, render scale 70%, the Medium preset (baked sky) and MSAA off, each an A/B against
`gfxbench shipped`. `gfxbench` (`GraphicsBenchSwitch`) never saves, so the phone keeps its own settings. The report's
"each arm by itself" table gives each setting's GPU ms with the screen size, render scale and AA it was drawn with.

**Which code runs.** Each item names its own `branch` for the APK, but the QUEUE is `queue.json` of the checkout
`phone_bench.py` runs from (the build worktree), and the simulation runs whatever that worktree has checked out.
`androidbuild.ps1` moves that worktree to the item's branch at every build. So a queue change on a branch is seen only
once the worktree is on that branch; put a new item id beside a new build, because state is kept by id and an APK is
reused by branch name.

## 5. Before the Fold 8

The only phone data is Yash's Galaxy M36 (Mali-G68, Vulkan, 2340x1080, Quality Medium), one session on 2026-11-02
(`bugledger-android/yskha`): Menu_Main ~50 fps, **GPU-bound** (GPU ~19 ms, CPU busy 11.6 ms, 363 draws, 135 SetPass,
790k triangles; URP 4.9 ms, BehaviourUpdate 2.3, UGUI UpdateBatches 1.8, LateBehaviourUpdate 1.1), thermal status 2.
A Sirocco editor capture of 2026-12-02 (battery) put the spindle LOD itself at ~10 ms of CPU: the `spindle-lod` A/B
reports CPU and GPU both, because on a phone the LOD may cost more CPU than it saves on the GPU.

## 6. The night window on Gbox, shared with the video job by turns

Garrett, 2026-12-11: the bench uses Gbox, his PC, **only from 02:00 to 08:00**, when he is not using it, and the
video production job is told to use the same window. Video work running beside a benchmark ruins the numbers, so the
two **take turns, one unit of work at a time**; while one holds the PC, the other's cloud session analyses its last
results. A fix goes to the phone only after its simulation passes, every night, with no one at the keyboard.

- **The task**: Windows scheduled task "Cosmic Shore Phone Bench", daily at 02:00, stopped after 6 h, hidden; it
  runs `C:\CosmicShoreBuild\phone_bench_watch.ps1`, which keeps `phone_bench.py watch` running in the build worktree
  inside the window and at 08:00 kills the bench's own process tree (never another Unity: a person's editor may be
  open on another checkout). A unit cut off early runs again the next night; a simulation that failed gets one fresh
  try per night. Log: `C:\CosmicShoreBuild\phone_bench_watch.log`.
- **The turns**: `Tools/Perf/phone_bench/gbox_turn.py` takes `C:\GboxNight\turn.lock` for each PC-heavy unit (the
  sim warm-up, each sim step try, each APK build) and gives it back after; if the other job waits
  (`C:\GboxNight\waiting\<owner>`), it gets the next turn. Phone steps load only the phone and take no turn. It
  starts no unit that cannot finish by 08:00. A hung editor is cut off at twice the step's expected length.
- **The protocol** (for the video job to adopt), also at `C:\GboxNight\PROTOCOL.md`: create the lock exclusively,
  JSON `{"owner", "pid", "started", "expected_end", "what"}`; if it exists, touch `waiting\<owner>` and retry each
  minute; stale = pid dead or past `expected_end` + 15 min; release as soon as the unit ends and let a waiting job go
  first; start nothing that cannot finish by 08:00; at 08:00 kill only your own processes. Until the video job takes
  the lock, the bench also yields to its processes (Unity on `D:\FlywheelGbox*`, `D:\ReelNight`, `D:\StoryWork`;
  `ffmpeg`).
- **By hand in the daytime**: `PHONE_BENCH_NO_TURN=1` skips the turns (only with Garrett's say-so: the day is his).
