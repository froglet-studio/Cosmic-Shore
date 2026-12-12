# Performance — where it stands (report for the core four)

**From:** the performance sessions (branch `perf/performance-optimization`, merged into `Ys-bleeding-edge`), 2026-10-15.
**Record:** `Docs/PERFORMANCE_OPTIMIZATION.md` (the plan, the lever table, the measured-dead list, the method).
**Resolve loop:** `/perf-hunt`. **Daily check:** `.github/workflows/perf-daily.yml`.

## 1. In one minute

- **The target** (Yash, 2026-10-14): 100,000 prisms at 60+ fps on a phone — at least twice today's performance.
- **The prisms are not the cost.** 103k instanced prisms render at 122 fps in the lab; the scene with the MOST prisms
  (S4 Scurry, 69k) is the fastest scenario. What costs the frame is what grows beside them: spindles and snow
  (~40k transparent renderers in a grown Lattice), fauna body-sync and AI continuations (S5 Wildlife Liberation,
  19.8 fps with only 13k prisms), a ~10 ms fixed floor, and a 15.9 ms collider-LOD sweep spike.
- **The first regression the system caught (2026-10-15):** the lava lamp fell from 100+ to 19-30 fps. An Amoebius A/B of two
  commits named three new per-frame costs (the Charge crystal arcs, the first-login guide's scene searches, the spotlight's
  text measuring); Yash's Profiler confirmed the arcs at 21 ms of a 36 ms frame. Fixed the same day and on `bleeding-edge`
  (#1098). The Unity after-number is still owed (T-20261015-7edd).
- **Every `Prism` draws through entities** (audit, record §1.2): the config is on, nothing opts out, the only gate is the
  device probe. What is NOT a prism and still has a GameObject renderer each is the spindles (~40k in a grown Lattice,
  SRP-batchable already) and the snow shards: levers L1 and L6, Garrett's ecology area.
- **No phone has ever been measured.** The device gate may drop every prism to the 12.9x slower legacy path on a
  phone without compute/Vulkan. That is the first thing the phone plan measures (§3.6 of the record).
- **Measuring is automatic, and there is no other editor UI.** In Play mode the editor captures by itself, once per
  scene, after the scene has run long enough (S2 8 min, Skim Race 90 s, S5 2 min, any other scene 90 s;
  `PerfAutoCapture`), and writes burst + diag + prof + renderers + cells + console + cameras as ONE JSON; after Play
  the editor sends it to Claude by itself (no question); the daily sweep judges it against its baseline and files a team task when something got
  worse. Ask any Claude session "performance status" or "what should I test" for the rest.

## 1a. Waiting on Garrett (Yash, 2026-10-15: "tell this to Garrett, this has to [reach him] next time he works")

Four performance items were waiting on Garrett. On 2026-10-17 Yash took the first three over ("Garrett is busy, we do
them ourselves"); what was done is below, so Garrett only needs to look, not build. Open
ones are on the swim lanes board (`/swimlanes`; Froglet Tasks, where they were tickets, was retired on 2026-11-20).

1. **Charge light sleep size: done** (T-20261015-a5a5 closed). Kept at 24 px radius; between 24 and 64 px the arcs now
   update every other frame (`halfRateBelowScreenRadiusPixels`). Garrett may still retune either number in the profile.
2. **AOE explosions: pooled, and the real allocator fixed** (T-20261015-fafa closed). The Squirrel's ring spawner is
   reused instead of instantiated. Measuring it showed the cost was the crystal-to-ring morph rebuilding the whole
   crystal mesh each collect; that is cached now. Skim Race impactor allocation 5.53 -> 3.41 KB/frame in Amoebius, back
   under its baseline. The damage blasts are not pooled (their hit ledgers assume a fresh instance).
3. **Spindles: an LOD is built, waiting on Unity** (2026-10-20, Garrett's ask, `cece/gallant-keller-6mr1u4`,
   `Docs/SPINDLE_LOD.md`). The 10-17 size LOD hid nothing because it measured a limb's bounding sphere; a spindle is
   a wire and goes sub-pixel by THICKNESS. Three tiers (the untouched braid; the braid converging into one thread;
   the thread alone, drawn instanced while still). Needs a first look in Unity and an S2 A/B with the profile's
   `lodEnabled` on and off. Snow (lever L6) is drawn instanced now, ~4.2k renderers fewer, same density.
4. **Switch on the daily performance check** (T-20261015-f106). GitHub runs the scheduled workflow only from the
   default branch; it is merged into `bleeding-edge` now, so it needs one manual run to confirm its artifacts.

## 2. How a number reaches this report

1. Someone plays with Code Optimization = Release; the editor captures by itself after the scene's time (labelled by
   the scene's scenario: S2, SkimRace, S5; the badge counts down).
2. The editor shares the file: after Play stops, the editor sends it by itself, with no question, to the person's `bugledger/<user>` branch.
3. `perf_hunt.py sweep` (daily, or any session) reads every branch, judges validity first (Debug, Deep Profile, a frame
   cap, Burst off, a second camera: not a number), compares with `Docs/perf/baselines.json`, and writes the block below.
4. A regression is listed in the block below and in `Docs/perf/status.json`; `/perf-hunt` fixes it with a before/after.

## 3. Open measurements (who can take them)

Still owed: the S2 Lattice capture, the Skim Race Release capture (the Burst
check the 10-08 fix still owes, and the `PoolRefill.Squirrel Prism` ~9 KB/frame lead), and the S5 capture (the L8
go/no-go). Yash has offered to take editor tests.

<!-- perf_hunt:begin (generated by Tools/Build/perf_hunt.py; do not edit) -->

_Last sweep: 2026-12-12T21:05:51Z (`python3 Tools/Build/perf_hunt.py sweep`). Baselines: `Docs/perf/baselines.json` (editor captures), `Docs/perf/amoebius_baselines.json` (Amoebius markers)._

**Static gates:** 1 FAILING

| Gate | Result |
|---|---|
| mathf params alloc | FAIL - mathf-params-alloc check: 1 FAILURE(S) |
| burst MathF (swarm pose) | OK - burst pose gate: OK |
| burst MathF (substrate) | OK - burst substrate gate: OK |
| console logging | OK - console-logging check: 0 PROBLEM(S) (3384 files) |
| per-frame allocation scan | OK - 58 finding(s) (update 0, yield-new-in-loop 46, yield-null loops 12) - was 78 |

**Editor captures sent to Claude from the editor:** 582 on 239 branch(es)

| Scene / label | By | When | Commit | CPU busy ms | p95 ms | GC KB/f | Prisms | Verdict |
|---|---|---|---|---:|---:|---:|---:|---|
| MinigameSkimRace\|S_SkimRace_I2 | yskha | 2026-10-08 06:35:23 | - | 13.12 | 19.87 | 30.22 | 9568 | invalid: not compared - ERROR  0.32 ms/frame of Burst jobs ran as MANAGED code (ShellContactQueryJob 0.23 ms, PrismRender.TransformFlush 0.06 ms, LOD.Sweep 0.03 ms) - the Burst fix is not in effect; read the 'burst' section |
| MinigameRegatta\|MinigameRegatta | belac | 2026-10-16 11:07:58 | - | 8.69 | 21.26 | 47.02 | 26945 | within baseline (WARN contaminated: frame cap active) |
| MinigameRegatta\|MinigameRegatta | belac | 2026-10-16 13:10:56 | - | 7.38 | 14.56 | 32.78 | 21841 | REGRESSION (WARN contaminated: frame cap active): marker Inl_UniversalRenderTotal 0.9318 -> 1.3824 ms/frame (+48%); marker UniTaskLoopRunnerPreLateUpdate 0.0007 -> 0.3666 ms/frame (+52271%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-16 14:51:10 | - | 6.48 | 19.19 | 84.01 | 10830 | within baseline (WARN contaminated: frame cap active, Third Eye / extra camera) |
| MinigameRegatta\|MinigameRegatta | belac | 2026-10-16 15:13:50 | - | 2.15 | 9.13 | 89.49 | 2480 | REGRESSION (WARN contaminated: frame cap active): gcKB 47.01902389526367 -> 89.48501586914062 (+90%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-16 15:42:28 | - | 6.01 | 18.97 | 96.07 | 12793 | REGRESSION (WARN contaminated: frame cap active): marker LateBehaviourUpdate 0.3973 -> 0.6018 ms/frame (+51%) |
| Menu_Main\|Garland | mrglo | 2026-10-16 16:35:36 | - | 3.85 | 18.77 | 117.82 | 16882 | within baseline (WARN contaminated: frame cap active, Game view unfocused) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-17 06:15:18 | - | 7.38 | 19.17 | 92.31 | 11442 | within baseline (WARN contaminated: frame cap active, Third Eye / extra camera) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-17 06:25:43 | - | 5.92 | 18.69 | 107.79 | 11966 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): gcKB 84.00566864013672 -> 107.78675079345703 (+28%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-17 07:09:38 | - | 6.05 | 19.34 | 93.89 | 12409 | within baseline (WARN contaminated: frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | belac | 2026-10-19 10:20:15 | - | 9.98 | 14.78 | 16.04 | 10920 | within baseline (WARN contaminated: frame cap active) |
| MinigameSwitchback\|MinigameSwitchback | belac | 2026-10-19 10:25:46 | - | 4.48 | 11.04 | 55.60 | 7814 | within baseline (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | belac | 2026-10-19 10:59:37 | - | 9.01 | 11.45 | 15.97 | 9013 | improved (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | belac | 2026-10-19 14:21:51 | - | 9.21 | 12.39 | 18.53 | 21272 | improved (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | belac | 2026-10-20 13:42:29 | - | 8.69 | 11.39 | 16.52 | 16696 | improved (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | owner | 2026-10-20 15:40:21 | - | 10.34 | 22.80 | 46.97 | 14022 | within baseline (WARN contaminated: frame cap active, Game view unfocused) |
| MinigameBloomrush\|MinigameBloomrush | owner | 2026-10-20 15:47:52 | - | 130.14 | 201.88 | 123.44 | 7460 | within baseline (WARN contaminated: frame cap active) |
| MinigameBloomrush\|MinigameBloomrush | owner | 2026-10-20 16:02:48 | - | 220.80 | 304.67 | 190.07 | 3739 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 130.13706970214844 -> 220.8030242919922 (+70%); p95Ms 201.87890625 -> 304.6697998046875 (+51%); gcKB 123.43673706054688 -> 190.07241821289062 (+54%); marker PlayerLoop 126.5328 -> 211.6232 ms/frame (+67%); marker CoroutinesDelayedCalls 84.1366 -> 170.3202 ms/frame (+102%); marker BehaviourUpdate 5.541 -> 7.8674 ms/frame (+42%); marker Physics.Simulate 1.4195 -> 2.5316 ms/frame (+78%); marker UGUI.Rendering.UpdateBatches 1.0869 -> 1.6051 ms/frame (+48%); marker LightFauna.Hunt 0.016 -> 0.858 ms/frame (+5262%) |
| MinigameBreakwater\|MinigameBreakwater | owner | 2026-10-20 16:21:58 | - | 7.45 | 23.01 | 48.00 | 6640 | within baseline (WARN contaminated: frame cap active) |
| MinigameWaystation\|MinigameWaystation | belac | 2026-10-20 16:43:41 | - | 4.04 | 11.30 | 47.96 | 1060 | within baseline (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | owner | 2026-10-20 16:51:27 | - | 22.63 | 31.11 | 25.73 | 29438 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 22.62531852722168 (+119%); p95Ms 22.80489730834961 -> 31.10999870300293 (+36%); marker PlayerLoop 12.32 -> 22.5357 ms/frame (+83%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 6.3619 ms/frame (+80%); marker BehaviourUpdate 1.7693 -> 3.9895 ms/frame (+125%); marker Inl_UniversalRenderTotal 2.0078 -> 3.3711 ms/frame (+68%); marker Animators.Update 0.3682 -> 0.6994 ms/frame (+90%); marker CoroutinesDelayedCalls 0.1594 -> 0.6503 ms/frame (+308%); marker LightFauna.Tick.PrismScan 0.0977 -> 0.3934 ms/frame (+303%); marker Physics.Simulate 0.0989 -> 0.3538 ms/frame (+258%) |
| MinigameRegatta\|MinigameRegatta | owner | 2026-10-20 17:15:02 | - | 8.44 | 28.95 | 38.87 | 3535 | within baseline (WARN contaminated: frame cap active) |
| MinigameRegatta\|MinigameRegatta | owner | 2026-10-20 17:33:05 | - | 11.90 | 30.06 | 23.24 | 2474 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 8.438409805297852 -> 11.8966703414917 (+41%); marker Inl_UniversalRenderTotal 1.3349 -> 2.2512 ms/frame (+69%); marker BehaviourUpdate 1.322 -> 2.0793 ms/frame (+57%); marker UGUI.Rendering.UpdateBatches 0.4972 -> 0.7372 ms/frame (+48%) |
| MinigameRegatta\|MinigameRegatta | owner | 2026-10-20 17:38:22 | - | 26.55 | 54.18 | 136.38 | 2563 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 8.438409805297852 -> 26.546234130859375 (+215%); p95Ms 28.951602935791016 -> 54.175899505615234 (+87%); gcKB 38.86630630493164 -> 136.3773956298828 (+251%); marker PlayerLoop 13.8741 -> 30.6687 ms/frame (+121%); marker Inl_UniversalRenderTotal 1.3349 -> 2.5698 ms/frame (+93%); marker CoroutinesDelayedCalls 0.1523 -> 0.955 ms/frame (+527%); marker LateBehaviourUpdate 0.4564 -> 0.8877 ms/frame (+95%) |
| MinigameWaystation\|MinigameWaystation | belac | 2026-10-21 15:31:05 | - | 3.92 | 10.76 | 50.72 | 1159 | within baseline (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | belac | 2026-10-22 15:46:15 | - | 9.91 | 13.18 | 16.96 | 17299 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.5177 -> 2.0018 ms/frame (+32%) |
| MinigameWrasseRun\|MinigameWrasseRun | owner | 2026-10-22 23:06:22 | - | 18.92 | 22.65 | 21.31 | 2151 | within baseline (WARN contaminated: frame cap active, Third Eye / extra camera) |
| MinigameThresherTime\|MinigameThresherTime | owner | 2026-10-22 23:28:43 | - | 20.48 | 39.18 | 27.32 | 7005 | within baseline (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | owner | 2026-10-22 23:39:13 | - | 30.48 | 47.67 | 32.74 | 13026 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): cpuBusyMs 10.338772773742676 -> 30.480070114135742 (+195%); p95Ms 22.80489730834961 -> 47.67159652709961 (+109%); marker PlayerLoop 12.32 -> 29.2043 ms/frame (+137%); marker Inl_UniversalRenderTotal 2.0078 -> 9.5487 ms/frame (+376%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 6.5698 ms/frame (+86%); marker BehaviourUpdate 1.7693 -> 4.7321 ms/frame (+167%); marker LateBehaviourUpdate 0.8621 -> 1.6474 ms/frame (+91%) |
| MinigameWreckingBall\|MinigameWreckingBall | owner | 2026-10-22 23:43:30 | - | 31.62 | 67.52 | 30.91 | 11350 | within baseline (WARN contaminated: frame cap active) |
| Menu_Main\|MinigameRegatta | owner | 2026-10-22 23:56:25 | - | 38.89 | 66.08 | 409.84 | 4948 | within baseline (WARN contaminated: frame cap active) |
| MinigameRegatta\|MinigameRegatta | owner | 2026-10-23 00:24:45 | - | 3.02 | 23.03 | 61.11 | 3042 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): gcKB 38.86630630493164 -> 61.10776138305664 (+57%) |
| MinigameHijack\|MinigameHijack | owner | 2026-10-23 13:50:32 | - | 16.24 | 29.73 | 18.93 | 4791 | within baseline (WARN contaminated: frame cap active) |
| MinigameDustup\|MinigameDustup | owner | 2026-10-23 13:56:52 | - | 16.52 | 26.85 | 22.06 | 10895 | within baseline (WARN contaminated: frame cap active) |
| MinigameTapestry\|MinigameTapestry | owner | 2026-10-23 14:02:10 | - | 10.80 | 30.73 | 23.88 | 1095 | within baseline (WARN contaminated: frame cap active) |
| MinigameBroadside\|MinigameBroadside | owner | 2026-10-23 14:13:05 | - | 22.81 | 42.91 | 31.70 | 14402 | within baseline (WARN contaminated: frame cap active) |
| Menu_Main\|Garland | owner | 2026-10-23 19:42:57 | - | 26.56 | 42.69 | 24.08 | 15703 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 26.555517196655273 (+157%); p95Ms 22.80489730834961 -> 42.69499588012695 (+87%); marker PlayerLoop 12.32 -> 26.4649 ms/frame (+115%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 8.6272 ms/frame (+144%); marker BehaviourUpdate 1.7693 -> 4.157 ms/frame (+135%); marker Inl_UniversalRenderTotal 2.0078 -> 3.5404 ms/frame (+76%); marker LateBehaviourUpdate 0.8621 -> 2.0219 ms/frame (+135%); marker Animators.Update 0.3682 -> 0.6937 ms/frame (+88%); marker CoroutinesDelayedCalls 0.1594 -> 0.5622 ms/frame (+253%); marker Physics.Simulate 0.0989 -> 0.3397 ms/frame (+243%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-25 15:19:30 | - | 8.76 | 23.27 | 88.84 | 12344 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera, Game view unfocused): cpuBusyMs 6.47861385345459 -> 8.757814407348633 (+35%); p95Ms 19.186302185058594 -> 23.271499633789062 (+21%); marker LateBehaviourUpdate 0.3973 -> 2.44 ms/frame (+514%) |
| Menu_Main\|S2-4min | owner | 2026-10-25 18:18:12 | - | 17.64 | 25.08 | 19.72 | 12285 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|SkimRace | owner | 2026-10-25 18:21:41 | - | 14.90 | 33.35 | 29.54 | 10128 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-10-26 12:00:55 | - | 22.15 | 26.83 | 20.12 | 11992 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-4min | belac | 2026-10-27 16:26:36 | - | 6.26 | 11.72 | 24.42 | 10867 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-10-27 16:30:36 | - | 6.63 | 11.56 | 23.64 | 17900 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 23.63743019104004 (+47%) |
| Menu_Main\|S2-4min | will | 2026-10-28 11:13:55 | - | 6.63 | 10.25 | 42.38 | 9301 | invalid: not compared - ERROR  0.77 ms/frame of Burst jobs ran as MANAGED code (UpdateOldEntitiesGraphicsChunksJob 0.30 ms, EmitDrawCommandsJob 0.13 ms, DrawBinSort:MergeSlicesJob 0.08 ms, ShellContactQueryJob 0.04 ms) - the Burst fix is not in effect; read the 'burst' section; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameSwitchback\|MinigameSwitchback | belac | 2026-10-28 17:17:22 | - | 6.16 | 11.57 | 30.48 | 4840 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 4.477152347564697 -> 6.15824031829834 (+38%); marker BehaviourUpdate 1.083 -> 1.5683 ms/frame (+45%); marker LateBehaviourUpdate 0.2424 -> 0.5042 ms/frame (+108%); marker Fauna.BodySync 0.1876 -> 0.4207 ms/frame (+124%) |
| Menu_Main\|S2-4min | belac | 2026-10-28 17:30:54 | - | 5.74 | 11.62 | 31.04 | 9968 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-10-28 17:34:54 | - | 6.59 | 11.68 | 21.86 | 11629 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.857921600341797 (+36%) |
| MinigameThresherTime\|MinigameThresherTime | belac | 2026-10-29 14:55:44 | - | 7.18 | 11.34 | 27.78 | 14940 | not adopted as a baseline (frame cap active) |
| MinigameWaystation\|MinigameWaystation | belac | 2026-10-29 14:58:54 | - | 4.45 | 11.18 | 46.26 | 1390 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 0.6375 -> 1.2 ms/frame (+88%); marker Fauna.BodySync 0.0623 -> 0.3553 ms/frame (+470%) |
| Menu_Main\|S2-4min | belac | 2026-10-29 15:04:16 | - | 7.24 | 18.66 | 25.15 | 11876 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-10-29 15:08:17 | - | 6.32 | 11.98 | 28.76 | 15048 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): gcKB 16.043190002441406 -> 28.762649536132812 (+79%); marker CoroutinesDelayedCalls 0.0084 -> 0.3211 ms/frame (+3723%) |
| MinigameSwitchback\|MinigameSwitchback | belac | 2026-10-29 15:11:52 | - | 5.78 | 11.29 | 32.11 | 4667 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 4.477152347564697 -> 5.779377460479736 (+29%); marker BehaviourUpdate 1.083 -> 1.5775 ms/frame (+46%); marker LateBehaviourUpdate 0.2424 -> 0.4651 ms/frame (+92%); marker Fauna.BodySync 0.1876 -> 0.4483 ms/frame (+139%) |
| MinigameSerpentTime\|MinigameSerpentTime | owner | 2026-10-29 15:44:22 | - | 18.33 | 30.01 | 32.19 | 12747 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-10-29 16:04:10 | - | 18.54 | 43.83 | 37.17 | 8210 | not adopted as a baseline (frame cap active) |
| MinigameSerpentTime\|MinigameSerpentTime | owner | 2026-10-29 16:07:48 | - | 38.53 | 72.97 | 182.25 | 21450 | not adopted as a baseline (frame cap active) |
| MinigameWarpline\|MinigameWarpline | owner | 2026-10-29 16:56:13 | - | 44.45 | 129.32 | 118.06 | 5072 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-10-29 17:04:35 | - | 17.36 | 22.60 | 23.82 | 16734 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 17.35512351989746 (+68%); marker PlayerLoop 12.32 -> 17.0472 ms/frame (+38%); marker BehaviourUpdate 1.7693 -> 2.5042 ms/frame (+42%); marker CoroutinesDelayedCalls 0.1594 -> 0.4304 ms/frame (+170%); marker LightFauna.Tick.PrismScan 0.0977 -> 0.3346 ms/frame (+242%) |
| MinigameScurryMultiplayer_Gameplay\|MinigameScurryMultiplayer_Gameplay | owner | 2026-10-29 17:08:19 | - | 18.54 | 20.84 | 17.57 | 25415 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-10-30 10:49:54 | - | 4.74 | 11.10 | 47.16 | 10627 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-10-30 10:53:54 | - | 6.37 | 11.66 | 23.69 | 13871 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 23.686622619628906 (+48%) |
| Menu_Main\|S2-4min | belac | 2026-10-30 15:57:18 | - | 8.14 | 13.11 | 19.15 | 15746 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-10-30 16:04:24 | - | 10.06 | 13.55 | 23.08 | 16463 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-10-30 16:08:25 | - | 10.79 | 16.13 | 18.36 | 24280 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.5177 -> 2.5941 ms/frame (+71%); marker Inl_UniversalRenderTotal 1.6261 -> 2.4198 ms/frame (+49%); marker CoroutinesDelayedCalls 0.0084 -> 0.6112 ms/frame (+7176%) |
| Menu_Main\|S2-4min | belac | 2026-10-30 16:50:58 | - | 7.49 | 14.07 | 22.18 | 18909 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameThresherTime | belac | 2026-10-30 16:54:58 | - | 10.75 | 12.49 | 186.94 | 5386 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameRegatta\|MinigameRegatta | belac | 2026-10-30 17:08:25 | - | 9.04 | 13.79 | 61.29 | 18674 | REGRESSION (WARN contaminated: frame cap active): gcKB 47.01902389526367 -> 61.291324615478516 (+30%); marker Inl_UniversalRenderTotal 0.9318 -> 1.5055 ms/frame (+62%); marker LateBehaviourUpdate 0.1986 -> 1.202 ms/frame (+505%); marker UGUI.Rendering.UpdateBatches 0.2623 -> 0.4665 ms/frame (+78%) |
| Menu_Main\|S2-4min | owner | 2026-10-31 12:06:03 | - | 11.25 | 22.44 | 49.76 | 14022 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-10-31 12:10:01 | - | 11.28 | 22.77 | 41.87 | 15115 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.7693 -> 3.5731 ms/frame (+102%); marker LateBehaviourUpdate 0.8621 -> 2.0744 ms/frame (+141%); marker BlackHole.Tick 0.0116 -> 1.411 ms/frame (+12064%); marker BlackHole.Field 0.0028 -> 1.3736 ms/frame (+48957%); marker CoroutinesDelayedCalls 0.1594 -> 0.5385 ms/frame (+238%); marker LightFauna.Tick.PrismScan 0.0977 -> 0.4579 ms/frame (+369%) |
| MinigameBurrowRun\|MinigameBurrowRun | owner | 2026-10-31 12:53:35 | - | 2.25 | 18.62 | 104.03 | 263 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot | owner | 2026-10-31 13:13:03 | - | 8.69 | 22.19 | 60.67 | 3177 | not adopted as a baseline (frame cap active) |
| MinigameHijack\|MinigameHijack | owner | 2026-10-31 13:16:29 | - | 5.39 | 19.16 | 94.65 | 3894 | REGRESSION (WARN contaminated: frame cap active): gcKB 18.92774772644043 -> 94.64755249023438 (+400%) |
| MinigameThresherTime\|MinigameThresherTime | owner | 2026-10-31 13:21:04 | - | 9.33 | 22.97 | 102.84 | 9258 | REGRESSION (WARN contaminated: frame cap active): gcKB 27.322933197021484 -> 102.84180450439453 (+276%) |
| MinigameWrasseRun\|MinigameWrasseRun | owner | 2026-10-31 13:26:13 | - | 8.66 | 22.42 | 62.81 | 1864 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): gcKB 21.30614471435547 -> 62.80649948120117 (+195%) |
| Menu_Main\|S2-4min | owner | 2026-10-31 13:34:18 | - | 10.64 | 22.41 | 47.97 | 12050 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-10-31 13:46:04 | - | 10.93 | 23.09 | 38.01 | 12248 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | owner | 2026-10-31 13:50:03 | - | 10.17 | 21.96 | 51.57 | 12599 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): marker LateBehaviourUpdate 0.8621 -> 2.1781 ms/frame (+153%) |
| MinigameTapestry\|MinigameTapestry | owner | 2026-11-01 17:39:16 | - | 5.79 | 18.95 | 102.52 | 1521 | REGRESSION (WARN contaminated: frame cap active): gcKB 23.88235092163086 -> 102.5220947265625 (+329%) |
| MinigameWaystation\|MinigameWaystation | owner | 2026-11-01 17:44:33 | - | 8.22 | 25.67 | 74.63 | 1824 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-01 17:58:18 | - | 10.17 | 22.97 | 73.08 | 12157 | not adopted as a baseline (frame cap active) |
| MinigameSerpentTime\|froglet-compute-Serpent_SerpentTime_I3 | shombith | 2026-11-02 01:32:05 | - | 19.05 | 61.46 | 108.38 | 5665 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | belac | 2026-11-02 09:13:10 | 5d1cdb5461 | 6.11 | 11.59 | 29.10 | 12590 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-02 09:20:36 | 5d1cdb5461 | 6.24 | 11.84 | 25.79 | 9770 | not adopted as a baseline (frame cap active) |
| Menu_Main\|menu-main | yskha-phone | 2026-11-02 11:59:39 | unknown | 11.64 | 25.03 | 13.87 | 6797 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-02 16:37:16 | b9823ab119 | 6.56 | 11.75 | 29.21 | 12097 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-02 16:42:46 | 8af5922bd3 | 20.80 | 36.09 | 31.23 | 11653 | not adopted as a baseline (frame cap active) |
| MinigameAstroLeague\|MinigameAstroLeague | owner | 2026-11-02 16:46:49 | 8af5922bd3 | 9.09 | 22.36 | 62.95 | 4401 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-03 15:54:02 | 71415b752c | 7.82 | 10.87 | 19.52 | 8478 | not adopted as a baseline (frame cap active) |
| MinigameDustup\|MinigameDustup | belac | 2026-11-03 15:59:27 | 71415b752c | 3.50 | 10.81 | 66.43 | 26350 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-04 12:12:00 | 71415b752c | 7.63 | 11.82 | 19.44 | 12338 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-11-04 12:16:00 | 71415b752c | 7.95 | 13.32 | 21.87 | 15747 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): gcKB 16.043190002441406 -> 21.868804931640625 (+36%); marker CoroutinesDelayedCalls 0.0084 -> 0.3919 ms/frame (+4565%) |
| Menu_Main\|S2-4min | owner | 2026-11-04 15:46:39 | 2de1ef2b30 | 12.95 | 23.79 | 218.92 | 12828 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | owner | 2026-11-04 15:50:39 | 2de1ef2b30 | 13.54 | 22.81 | 199.98 | 16160 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera, Game view unfocused): cpuBusyMs 10.338772773742676 -> 13.541444778442383 (+31%); gcKB 46.97063446044922 -> 199.97567749023438 (+326%); marker Inl_UniversalRenderTotal 2.0078 -> 3.3198 ms/frame (+65%); marker BehaviourUpdate 1.7693 -> 2.6455 ms/frame (+50%) |
| Menu_Main\|S2-4min | belac | 2026-11-05 09:31:12 | 5851933830 | 7.75 | 11.87 | 20.90 | 10171 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-05 09:35:13 | 5851933830 | 12.66 | 18.09 | 27.40 | 14474 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): cpuBusyMs 9.977770805358887 -> 12.663067817687988 (+27%); p95Ms 14.783503532409668 -> 18.092304229736328 (+22%); gcKB 16.043190002441406 -> 27.397541046142578 (+71%); marker BehaviourUpdate 1.5177 -> 2.8409 ms/frame (+87%); marker Inl_UniversalRenderTotal 1.6261 -> 2.8242 ms/frame (+74%) |
| MinigameRampage\|MinigameRampage | belac | 2026-11-05 09:37:14 | 5851933830 | 22.80 | 41.42 | 37.73 | 27164 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-05 10:20:50 | 5851933830 | 5.95 | 11.55 | 38.77 | 7902 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-05 10:24:50 | 5851933830 | 5.74 | 11.44 | 41.03 | 8480 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 41.03079605102539 (+156%); marker BehaviourUpdate 1.5177 -> 2.0037 ms/frame (+32%) |
| Menu_Main\|S2-4min | belac | 2026-11-05 14:58:06 | 15f1d3ae0b | 9.07 | 13.52 | 27.69 | 12611 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-05 15:02:07 | 15f1d3ae0b | 8.16 | 14.77 | 34.21 | 15775 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 34.213130950927734 (+113%); marker BehaviourUpdate 1.5177 -> 2.3 ms/frame (+52%); marker CoroutinesDelayedCalls 0.0084 -> 0.4807 ms/frame (+5623%) |
| MinigameRegatta\|MinigameRegatta | belac | 2026-11-05 15:47:49 | 15f1d3ae0b | 6.92 | 12.13 | 56.16 | 16112 | REGRESSION (WARN contaminated: frame cap active): marker Inl_UniversalRenderTotal 0.9318 -> 1.769 ms/frame (+90%); marker LateBehaviourUpdate 0.1986 -> 0.8187 ms/frame (+312%) |
| MinigameRegatta\|MinigameRegatta | belac | 2026-11-05 15:58:46 | 76c6835e69 | 8.60 | 13.87 | 129.41 | 3644 | REGRESSION (WARN contaminated: frame cap active): gcKB 47.01902389526367 -> 129.4101104736328 (+175%); marker Inl_UniversalRenderTotal 0.9318 -> 1.421 ms/frame (+53%); marker LateBehaviourUpdate 0.1986 -> 1.2582 ms/frame (+534%) |
| Menu_Main\|S2-4min | belac | 2026-11-06 11:08:45 | 4e1fd31946 | 6.60 | 11.44 | 25.87 | 13195 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-06 11:12:45 | 4e1fd31946 | 6.52 | 12.07 | 27.18 | 20238 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 27.179731369018555 (+69%); marker CoroutinesDelayedCalls 0.0084 -> 0.2232 ms/frame (+2557%) |
| Menu_Main\|S2-4min | belac | 2026-11-06 12:02:45 | 5b66b96659 | 7.20 | 11.75 | 20.07 | 14964 | not adopted as a baseline (frame cap active) |
| MinigameSerpentTime\|MinigameSerpentTime | owner | 2026-11-07 21:10:11 | 92b8178408 | 10.28 | 30.41 | 41.98 | 14234 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | will | 2026-11-08 21:11:11 | 2cf1b6587f | 3.79 | 5.38 | 17.38 | 7742 | adopted as the baseline |
| Menu_Main\|S2-4min | will | 2026-11-08 21:21:01 | b4600128cd | 3.87 | 5.02 | 16.20 | 4424 | within baseline (WARN contaminated: Game view unfocused) |
| Menu_Main\|S2-4min | will | 2026-11-08 21:30:35 | b4600128cd | 3.64 | 5.01 | 17.37 | 11975 | within baseline (WARN contaminated: Game view unfocused) |
| Menu_Main\|S2-4min | owner | 2026-11-09 00:02:57 | be2fdee4df | 34.09 | 96.75 | 36.30 | 11686 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| Menu_Main\|Garland | owner | 2026-11-09 00:06:59 | be2fdee4df | 41.23 | 134.07 | 83.32 | 14797 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera, Game view unfocused): cpuBusyMs 10.338772773742676 -> 41.225013732910156 (+299%); p95Ms 22.80489730834961 -> 134.0662078857422 (+488%); gcKB 46.97063446044922 -> 83.32081604003906 (+77%); marker PlayerLoop 12.32 -> 39.6628 ms/frame (+222%); marker Inl_UniversalRenderTotal 2.0078 -> 5.653 ms/frame (+182%); marker BehaviourUpdate 1.7693 -> 5.3917 ms/frame (+205%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 4.7208 ms/frame (+34%); marker LateBehaviourUpdate 0.8621 -> 1.9568 ms/frame (+127%); marker Animators.Update 0.3682 -> 0.6864 ms/frame (+86%); marker Physics.Simulate 0.0989 -> 0.5718 ms/frame (+478%); marker CoroutinesDelayedCalls 0.1594 -> 0.532 ms/frame (+234%); marker LightFauna.Feed 0.0298 -> 0.4161 ms/frame (+1296%) |
| Menu_Main\|S2-4min | belac | 2026-11-09 09:32:56 | 2cf1b6587f | 6.24 | 11.64 | 33.10 | 11523 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-09 09:36:56 | 2cf1b6587f | 7.10 | 11.15 | 25.98 | 15393 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 25.975727081298828 (+62%) |
| Menu_Main\|S2-4min | will | 2026-11-09 12:18:51 | d07176ee34 | 3.80 | 6.65 | 17.91 | 12339 | REGRESSION: p95Ms 5.383793830871582 -> 6.65119743347168 (+24%) |
| Menu_Main\|S2-4min | belac | 2026-11-09 13:16:08 | 061759bd2e | 6.82 | 11.81 | 22.69 | 11736 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | belac | 2026-11-09 13:23:33 | 061759bd2e | 9.52 | 13.83 | 20.71 | 9743 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-11-09 13:27:33 | 061759bd2e | 11.59 | 22.65 | 29.35 | 14242 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera, Game view unfocused): cpuBusyMs 9.977770805358887 -> 11.59131145477295 (+16%); p95Ms 14.783503532409668 -> 22.64839744567871 (+53%); gcKB 16.043190002441406 -> 29.350074768066406 (+83%); marker Inl_UniversalRenderTotal 1.6261 -> 3.5526 ms/frame (+118%); marker BehaviourUpdate 1.5177 -> 2.2042 ms/frame (+45%); marker CoroutinesDelayedCalls 0.0084 -> 0.8069 ms/frame (+9506%); marker LightFauna.Feed 0.0085 -> 0.3233 ms/frame (+3704%) |
| Menu_Main\|S2-4min | belac | 2026-11-09 15:10:21 | 061759bd2e | 6.84 | 11.60 | 33.70 | 11970 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-09 15:14:20 | 061759bd2e | 8.24 | 12.67 | 33.04 | 14384 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 33.03932571411133 (+106%); marker Inl_UniversalRenderTotal 1.6261 -> 2.1714 ms/frame (+34%) |
| MinigameSkimRace\|SkimRace | belac | 2026-11-09 15:51:00 | 061759bd2e | 11.08 | 16.31 | 43.16 | 10809 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-09 16:49:39 | 01c1200453 | 12.32 | 17.89 | 51.60 | 18980 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameBroadside\|MinigameBroadside | belac | 2026-11-09 16:52:19 | 01c1200453 | 9.96 | 17.30 | 46.05 | 23096 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-10 14:00:21 | 5b13c396a3 | 6.86 | 11.54 | 22.24 | 11747 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-10 14:04:20 | 5b13c396a3 | 6.82 | 11.84 | 28.96 | 14830 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 28.964256286621094 (+81%) |
| Menu_Main\|S2-4min | belac | 2026-11-10 15:56:56 | 6cbdaa0153 | 6.83 | 11.45 | 24.86 | 12117 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-11-10 16:00:56 | 6cbdaa0153 | 7.58 | 12.22 | 22.80 | 15906 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): gcKB 16.043190002441406 -> 22.804981231689453 (+42%); marker CoroutinesDelayedCalls 0.0084 -> 0.2595 ms/frame (+2989%) |
| MinigameWaystation\|MinigameWaystation | owner | 2026-11-10 23:15:55 | 6427e7682d | 14.23 | 22.72 | 19.94 | 977 | not adopted as a baseline (frame cap active) |
| MinigameScurryMultiplayer_Gameplay\|MinigameScurryMultiplayer_Gameplay | owner | 2026-11-10 23:25:15 | 6427e7682d | 17.77 | 20.56 | 18.36 | 25407 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-11 10:49:14 | 548ed93f01 | 11.26 | 16.77 | 28.10 | 12296 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-11 10:53:13 | 548ed93f01 | 8.16 | 11.98 | 20.19 | 13735 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 20.190166473388672 (+26%) |
| Menu_Main\|S2-4min | belac | 2026-11-11 15:29:31 | 8954c4e49d | 7.18 | 11.44 | 23.79 | 12078 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-11 15:33:30 | 8954c4e49d | 6.19 | 11.39 | 33.85 | 15585 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 33.85494613647461 (+111%) |
| Menu_Main\|S2-4min | belac | 2026-11-12 09:28:51 | 7e087c02da | 7.98 | 13.66 | 29.11 | 5719 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-12 09:56:10 | ab77ec1315 | 6.59 | 11.52 | 29.63 | 10904 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-12 10:03:31 | ab77ec1315 | 7.31 | 10.45 | 26.15 | 12091 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-11-12 10:07:31 | ab77ec1315 | 6.61 | 11.75 | 30.70 | 15479 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): gcKB 16.043190002441406 -> 30.703428268432617 (+91%) |
| Menu_Main\|S2-4min | belac | 2026-11-12 12:00:01 | 600b8489c5 | 9.19 | 12.68 | 33.72 | 14377 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-12 15:10:53 | 7e4929c824 | 6.91 | 11.50 | 31.43 | 10442 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-12 16:02:54 | b96740751f | 7.88 | 12.81 | 39.80 | 18514 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-12 22:46:45 | a25dd24ff1 | 14.40 | 25.28 | 24.50 | 12356 | not adopted as a baseline (frame cap active) |
| MinigameHeadlong\|MinigameHeadlong | owner | 2026-11-12 22:51:52 | a25dd24ff1 | 12.26 | 31.51 | 43.14 | 8996 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-11-12 23:05:50 | a25dd24ff1 | 17.81 | 23.43 | 33.71 | 15982 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 17.813039779663086 (+72%); marker PlayerLoop 12.32 -> 17.6846 ms/frame (+44%); marker BehaviourUpdate 1.7693 -> 2.4796 ms/frame (+40%) |
| Menu_Main\|S2-4min | belac | 2026-11-13 11:14:48 | 670833c62b | 6.87 | 11.69 | 22.77 | 12497 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-13 11:18:48 | 670833c62b | 8.27 | 12.89 | 21.83 | 16160 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.831436157226562 (+36%); marker Inl_UniversalRenderTotal 1.6261 -> 2.2327 ms/frame (+37%); marker CoroutinesDelayedCalls 0.0084 -> 0.2506 ms/frame (+2883%) |
| Menu_Main\|S2-4min | belac | 2026-11-13 11:51:30 | 670833c62b | 8.59 | 12.91 | 20.82 | 12331 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-13 11:55:31 | 670833c62b | 10.18 | 14.86 | 19.43 | 17953 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.5177 -> 2.5979 ms/frame (+71%); marker Animators.Update 0.3661 -> 0.5894 ms/frame (+61%); marker CoroutinesDelayedCalls 0.0084 -> 0.4178 ms/frame (+4874%) |
| Menu_Main\|S2-4min | belac | 2026-11-13 12:09:18 | 670833c62b | 8.34 | 12.82 | 25.34 | 11817 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-11-13 12:13:19 | 670833c62b | 8.70 | 12.58 | 18.95 | 19781 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): marker CoroutinesDelayedCalls 0.0084 -> 0.2373 ms/frame (+2725%) |
| MinigameWildlifeLiberation\|S5 | belac | 2026-11-13 12:30:59 | 670833c62b | 22.36 | 20.44 | 340.70 | 20001 | not adopted as a baseline (frame cap active) |
| MinigameRegatta\|MinigameRegatta | belac | 2026-11-13 12:38:00 | 670833c62b | 7.76 | 15.09 | 55.80 | 24118 | REGRESSION (WARN contaminated: frame cap active): marker Inl_UniversalRenderTotal 0.9318 -> 1.6492 ms/frame (+77%); marker LateBehaviourUpdate 0.1986 -> 0.5975 ms/frame (+201%) |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-11-13 12:44:34 | 670833c62b | 14.22 | 66.12 | 67.53 | 19552 | not adopted as a baseline (frame cap active) |
| MinigameBroadside\|MinigameBroadside | belac | 2026-11-13 12:50:47 | 670833c62b | 16.30 | 26.81 | 50.11 | 30107 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-13 15:24:03 | bbee6b66b4 | 8.52 | 11.65 | 55.11 | 12355 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | belac | 2026-11-13 15:35:06 | bbee6b66b4 | 11.43 | 15.61 | 26.38 | 34942 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | owner | 2026-11-13 19:11:07 | 1fec1eac4e | 12.47 | 32.02 | 45.98 | 3036 | not adopted as a baseline (frame cap active) |
| MinigameBroadside\|MinigameBroadside | owner | 2026-11-13 19:14:57 | 1fec1eac4e | 20.98 | 63.49 | 101.39 | 20727 | REGRESSION (WARN contaminated: frame cap active): p95Ms 42.91259765625 -> 63.485897064208984 (+48%); gcKB 31.695173263549805 -> 101.3946533203125 (+220%); marker BehaviourUpdate 3.7727 -> 5.5729 ms/frame (+48%); marker CoroutinesDelayedCalls 0.9913 -> 2.5879 ms/frame (+161%); marker LightFauna.Tick.PrismScan 0.5093 -> 1.8249 ms/frame (+258%); marker Fauna.BodySync 0.7631 -> 1.114 ms/frame (+46%); marker UniTaskLoopRunnerPreLateUpdate 0.0018 -> 0.6027 ms/frame (+33383%); marker LightFauna.Feed 0.2319 -> 0.4927 ms/frame (+112%); marker LightFauna.Tick.Vessels 0.0257 -> 0.3105 ms/frame (+1108%) |
| Menu_Main\|S2-4min | owner | 2026-11-13 20:18:12 | 1fec1eac4e | 25.41 | 46.65 | 217.77 | 12415 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-4min | owner | 2026-11-14 21:54:35 | d7e3f9d4c5 | 27.84 | 74.35 | 265.70 | 10823 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | owner | 2026-11-14 21:58:26 | d7e3f9d4c5 | 13.28 | 31.45 | 221.92 | 14320 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): cpuBusyMs 10.338772773742676 -> 13.282233238220215 (+28%); p95Ms 22.80489730834961 -> 31.446300506591797 (+38%); gcKB 46.97063446044922 -> 221.9208984375 (+372%); marker BehaviourUpdate 1.7693 -> 3.0493 ms/frame (+72%); marker LateBehaviourUpdate 0.8621 -> 1.1503 ms/frame (+33%) |
| Menu_Main\|S2-4min | shombith | 2026-11-15 00:34:03 | 4b1a7f4f00 | 13.04 | 22.38 | 23.78 | 11250 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameAstroLeague\|S2-4min | owner | 2026-11-15 23:47:09 | dc5d26ca58 | 29.64 | 191.88 | 697.15 | 4051 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-4min | belac | 2026-11-16 14:26:39 | c94805d58e | 6.49 | 11.89 | 28.87 | 10425 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-16 14:30:38 | c94805d58e | 7.16 | 11.00 | 22.86 | 11635 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 22.862226486206055 (+43%) |
| Voyage\|Voyage | shombith | 2026-11-16 19:43:35 | b102c3063b | 11.93 | 17.22 | 23.96 | 25120 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-16 19:50:49 | b102c3063b | 8.03 | 9.80 | 18.04 | 22848 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-17 01:55:59 | 846ce38d13 | 14.61 | 21.00 | 29.19 | 26236 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 02:50:34 | 339cdda62c | 18.79 | 29.38 | 31.13 | 36237 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 04:06:02 | 77b1f8b3d9 | 17.80 | 29.95 | 55.75 | 34994 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 04:51:54 | b8ae5f848a | 13.05 | 23.68 | 111.43 | 33765 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-17 12:43:07 | c64d7cfff6 | 6.69 | 11.77 | 21.71 | 9923 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-17 12:47:07 | c64d7cfff6 | 6.70 | 11.78 | 21.26 | 12679 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.263912200927734 (+33%) |
| Menu_Main\|S2-4min | belac | 2026-11-17 14:39:49 | 0785b412b6 | 14.42 | 19.37 | 21.95 | 13066 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Voyage\|Voyage | belac | 2026-11-17 14:51:16 | 0785b412b6 | 12.27 | 17.24 | 29.69 | 30194 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-17 15:19:22 | 3d37130f37 | 7.63 | 10.76 | 21.09 | 9973 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-17 15:23:21 | 3d37130f37 | 8.58 | 13.48 | 20.54 | 15362 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 20.53954315185547 (+28%); marker BehaviourUpdate 1.5177 -> 2.6336 ms/frame (+74%) |
| Menu_Main\|S2-4min | belac | 2026-11-17 15:30:45 | 3d37130f37 | 6.77 | 11.86 | 22.97 | 11855 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-17 15:34:45 | 3d37130f37 | 8.26 | 11.13 | 18.08 | 11819 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.5177 -> 2.8428 ms/frame (+87%) |
| Menu_Main\|S2-4min | belac | 2026-11-17 16:37:50 | 3d37130f37 | 6.99 | 11.17 | 23.02 | 12554 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-17 16:41:51 | 3d37130f37 | 8.40 | 11.91 | 18.45 | 18909 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.5177 -> 2.8063 ms/frame (+85%) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-17 18:26:58 | d976ee0b3f | 50.63 | 216.68 | 78.77 | 7418 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Voyage\|Voyage | shombith | 2026-11-17 21:28:50 | 38a287f7f1 | 12.75 | 20.47 | 23.60 | 26056 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 21:58:38 | baeb72fb9e | 16.08 | 28.43 | 66.42 | 33240 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 22:02:35 | baeb72fb9e | 15.51 | 22.98 | 31.27 | 26713 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 23:56:07 | e958b115c8 | 18.53 | 31.02 | 27.85 | 47208 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-18 00:34:34 | d976ee0b3f | 22.41 | 26.06 | 212.83 | 13301 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | owner | 2026-11-18 00:38:33 | d976ee0b3f | 14.66 | 30.77 | 197.17 | 17271 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 14.657666206359863 (+42%); p95Ms 22.80489730834961 -> 30.774404525756836 (+35%); gcKB 46.97063446044922 -> 197.1652069091797 (+320%); marker PlayerLoop 12.32 -> 16.0537 ms/frame (+30%); marker BehaviourUpdate 1.7693 -> 2.7269 ms/frame (+54%); marker CoroutinesDelayedCalls 0.1594 -> 1.2772 ms/frame (+701%); marker LightFauna.Tick.PrismScan 0.0977 -> 1.1366 ms/frame (+1063%) |
| Voyage\|Voyage | shombith | 2026-11-18 00:47:49 | 058d05deb1 | 17.82 | 31.60 | 50.87 | 34679 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-18 01:56:52 | d825919816 | 18.46 | 25.44 | 43.77 | 30519 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-18 02:18:21 | 5ffa35a5b9 | 18.46 | 28.63 | 49.81 | 32946 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-18 02:53:56 | 537d75b39e | 18.59 | 26.00 | 41.16 | 33915 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-11-18 02:59:58 | 537d75b39e | 64.03 | 98.56 | 148.14 | 97362 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slower | owner | 2026-11-19 00:31:43 | c27b60c308 | 69.78 | 235.69 | 53.65 | 9074 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| Menu_Main\|MinigameGrizzlyTime-slow | owner | 2026-11-19 00:38:22 | c27b60c308 | 416.17 | 1022.15 | 4037.25 | 3428 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-19 00:39:20 | c27b60c308 | 76.78 | 399.78 | 58.43 | 7625 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| Menu_Main\|S2-4min | belac | 2026-11-19 12:37:10 | 8ea5722c48 | 50.48 | 83.68 | 178.94 | 12550 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-19 14:18:19 | 8ea5722c48 | 8.36 | 11.77 | 20.93 | 9818 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-19 14:22:19 | 8ea5722c48 | 9.25 | 13.20 | 21.01 | 13736 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.006187438964844 (+31%); marker BehaviourUpdate 1.5177 -> 3.2912 ms/frame (+117%) |
| MinigameCleanerRam\|MinigameCleanerRam | owner | 2026-11-19 19:19:37 | 18e57dfeb4 | 15.41 | 31.73 | 429.65 | 1307 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-19 19:20:47 | 18e57dfeb4 | 165.80 | 400.71 | 158.67 | 7059 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-19 20:00:40 | 18e57dfeb4 | 39.60 | 57.01 | 402.27 | 13495 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-19 20:03:58 | 18e57dfeb4 | 41.39 | 77.31 | 357.27 | 15998 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-11-19 20:04:39 | 18e57dfeb4 | 34.16 | 69.75 | 314.41 | 16428 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 34.16160583496094 (+230%); p95Ms 22.80489730834961 -> 69.74749755859375 (+206%); gcKB 46.97063446044922 -> 314.4107666015625 (+569%); marker PlayerLoop 12.32 -> 33.7845 ms/frame (+174%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 10.8893 ms/frame (+208%); marker BehaviourUpdate 1.7693 -> 6.1086 ms/frame (+245%); marker Inl_UniversalRenderTotal 2.0078 -> 4.584 ms/frame (+128%); marker CoroutinesDelayedCalls 0.1594 -> 2.8803 ms/frame (+1707%); marker LightFauna.Tick.PrismScan 0.0977 -> 2.542 ms/frame (+2502%); marker LateBehaviourUpdate 0.8621 -> 1.8784 ms/frame (+118%); marker LightFauna.Feed 0.0298 -> 0.9729 ms/frame (+3165%); marker Animators.Update 0.3682 -> 0.5909 ms/frame (+60%); marker Physics.Simulate 0.0989 -> 0.4472 ms/frame (+352%) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-19 20:10:09 | 18e57dfeb4 | 380.15 | 401.16 | 147.23 | 8082 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | owner | 2026-11-19 20:12:54 | 18e57dfeb4 | 49.97 | 140.59 | 193.41 | 12018 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-11-19 20:17:01 | 18e57dfeb4 | 64.92 | 143.38 | 44.03 | 15049 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 64.91885375976562 (+528%); p95Ms 22.80489730834961 -> 143.38430786132812 (+529%); marker PlayerLoop 12.32 -> 66.1782 ms/frame (+437%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 15.0268 ms/frame (+325%); marker BehaviourUpdate 1.7693 -> 10.5324 ms/frame (+495%); marker CoroutinesDelayedCalls 0.1594 -> 6.5081 ms/frame (+3983%); marker Inl_UniversalRenderTotal 2.0078 -> 5.9946 ms/frame (+199%); marker LightFauna.Tick.PrismScan 0.0977 -> 5.6864 ms/frame (+5720%); marker LateBehaviourUpdate 0.8621 -> 3.6696 ms/frame (+326%); marker LightFauna.Feed 0.0298 -> 2.6971 ms/frame (+8951%); marker Physics.Simulate 0.0989 -> 1.1215 ms/frame (+1034%); marker Animators.Update 0.3682 -> 1.0628 ms/frame (+189%); marker LOD.Sweep 0.0233 -> 0.4989 ms/frame (+2041%); marker Fauna.BodySync 0.1756 -> 0.4161 ms/frame (+137%); marker LOD.Drain 0.0143 -> 0.3092 ms/frame (+2062%) |
| MinigameLandslide\|MinigameLandslide | owner | 2026-11-21 00:50:41 | 9b57d5606f | 4.97 | 25.33 | 192.88 | 19882 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-21 00:55:32 | 9b57d5606f | 23.45 | 42.93 | 29.65 | 25632 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-11-21 00:59:31 | 9b57d5606f | 20.31 | 34.69 | 205.02 | 28872 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 20.309356689453125 (+96%); p95Ms 22.80489730834961 -> 34.691802978515625 (+52%); gcKB 46.97063446044922 -> 205.0204620361328 (+336%); marker PlayerLoop 12.32 -> 20.0612 ms/frame (+63%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 6.308 ms/frame (+79%); marker BehaviourUpdate 1.7693 -> 2.957 ms/frame (+67%); marker Inl_UniversalRenderTotal 2.0078 -> 2.71 ms/frame (+35%); marker LateBehaviourUpdate 0.8621 -> 1.1441 ms/frame (+33%); marker CoroutinesDelayedCalls 0.1594 -> 0.3934 ms/frame (+147%) |
| MinigameCorona\|MinigameCorona | owner | 2026-11-21 01:03:23 | 9b57d5606f | 6.65 | 27.22 | 164.28 | 11918 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 01:46:45 | 9b57d5606f | 156.64 | 400.41 | 173.26 | 7720 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| MinigameFlatline\|MinigameFlatline | owner | 2026-11-21 01:55:00 | 9b57d5606f | 10.53 | 31.35 | 203.15 | 2275 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|MinigameFlatline-slow | owner | 2026-11-21 01:59:37 | 9b57d5606f | 79.50 | 286.20 | 1022.48 | 2463 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 02:00:42 | 9b57d5606f | 77.01 | 399.89 | 66.53 | 7464 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| MinigameRailrush\|MinigameRailrush-slow | owner | 2026-11-21 02:03:29 | 9b57d5606f | 37.91 | 150.64 | 436.71 | 4233 | not adopted as a baseline (frame cap active) |
| MinigameRailrush\|MinigameRailrush | owner | 2026-11-21 02:04:21 | 9b57d5606f | 35.90 | 137.86 | 341.04 | 4691 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 02:18:36 | 9b57d5606f | 86.29 | 377.90 | 54.19 | 8466 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 02:26:46 | - | 40.79 | 122.41 | 45.89 | 6702 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-11-21 03:31:04 | 87ba45b9a2 | 10.64 | 16.13 | 33.74 | 6935 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-21 03:33:51 | 87ba45b9a2 | 18.52 | 26.21 | 35.83 | 36140 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main | shombith | 2026-11-21 16:41:35 | 4e4f3eaa65 | 19.99 | 30.55 | 35.38 | 10279 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main | shombith | 2026-11-21 16:48:44 | 4e4f3eaa65 | 13.69 | 19.75 | 29.76 | 9573 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main | shombith | 2026-11-21 17:25:05 | f3fd8a7833 | 20.86 | 110.07 | 33.66 | 10727 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 18:39:32 | 2477604a45 | 55.10 | 220.96 | 477.31 | 6248 | not adopted as a baseline (frame cap active) |
| Voyage\|Menu_Main-slower | owner | 2026-11-21 18:40:55 | 2477604a45 | 451.14 | 783.68 | 4717.69 | 9545 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | owner | 2026-11-21 18:42:02 | 2477604a45 | 164.19 | 400.44 | 796.87 | 22712 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-21 18:46:32 | 2477604a45 | 32.14 | 46.16 | 317.69 | 4798 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-11-21 18:50:21 | 2477604a45 | 17.13 | 32.32 | 200.90 | 4798 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 17.126201629638672 (+66%); p95Ms 22.80489730834961 -> 32.32310104370117 (+42%); gcKB 46.97063446044922 -> 200.9027557373047 (+328%); marker PlayerLoop 12.32 -> 17.2362 ms/frame (+40%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 5.2659 ms/frame (+49%); marker Inl_UniversalRenderTotal 2.0078 -> 3.2818 ms/frame (+63%); marker BehaviourUpdate 1.7693 -> 3.2501 ms/frame (+84%) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 18:55:35 | 2477604a45 | 44.32 | 72.29 | 295.86 | 7533 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 19:05:26 | 2477604a45 | 53.32 | 131.46 | 368.37 | 6995 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-21 19:08:57 | 2477604a45 | 79.15 | 252.94 | 421.88 | 11678 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-21 19:13:52 | 2477604a45 | 139.71 | 337.19 | 89.26 | 7016 | not adopted as a baseline (frame cap active) |
| MinigameHedgerow\|MinigameHedgerow | owner | 2026-11-21 23:13:44 | 2477604a45 | 8.83 | 30.73 | 162.41 | 6307 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-11-21 23:22:38 | 2477604a45 | 15.62 | 31.07 | 166.26 | 19160 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 15.616087913513184 (+51%); p95Ms 22.80489730834961 -> 31.074495315551758 (+36%); gcKB 46.97063446044922 -> 166.25782775878906 (+254%); marker PlayerLoop 12.32 -> 16.5453 ms/frame (+34%); marker BehaviourUpdate 1.7693 -> 2.5381 ms/frame (+43%); marker CoroutinesDelayedCalls 0.1594 -> 0.8658 ms/frame (+443%); marker LightFauna.Tick.PrismScan 0.0977 -> 0.7281 ms/frame (+645%); marker LightFauna.Feed 0.0298 -> 0.2972 ms/frame (+897%) |
| Menu_Main\|MinigameRegatta | belac | 2026-11-23 09:52:49 | f4f6930898 | 6.32 | 12.61 | 174.23 | 25327 | not adopted as a baseline (frame cap active) |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-11-23 10:10:20 | f4f6930898 | 2.80 | 10.46 | 68.21 | 8959 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-23 13:46:40 | - | 3.26 | 17.55 | 160.95 | 11522 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 160.951171875 (+92%) |
| Voyage\|Voyage-slow | owner | 2026-11-23 19:17:08 | 4256b6c918 | 57.63 | 85.15 | 563.97 | 53554 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slower | owner | 2026-11-23 19:21:32 | 4256b6c918 | 148.12 | 220.37 | 365.25 | 85623 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-11-23 19:26:21 | 4256b6c918 | 28.00 | 38.55 | 238.04 | 14683 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-23 19:26:50 | 4256b6c918 | 22.10 | 40.62 | 208.07 | 14996 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | owner | 2026-11-23 19:34:41 | 4256b6c918 | 50.97 | 294.77 | 50.42 | 3852 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage-slow | owner | 2026-11-23 19:35:21 | 4256b6c918 | 48.49 | 209.94 | 49.42 | 5172 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | owner | 2026-11-23 19:43:12 | 4256b6c918 | 11.08 | 28.57 | 153.30 | 14070 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | owner | 2026-11-23 19:53:19 | 4256b6c918 | 3.56 | 23.02 | 192.09 | 4224 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | owner | 2026-11-23 20:48:58 | 4256b6c918 | 18.10 | 41.67 | 170.66 | 4227 | not adopted as a baseline (frame cap active) |
| Voyage\|Menu_Main-slow | owner | 2026-11-23 20:51:41 | 4256b6c918 | 50.18 | 46.48 | 395.81 | 642 | not adopted as a baseline (frame cap active) |
| MinigameDogFight\|MinigameDogFight | will | 2026-11-23 21:20:05 | aa2a38200f | 3.23 | 7.24 | 20.22 | 11441 | adopted as the baseline |
| Menu_Main\|MinigamePerchRun | will | 2026-11-23 21:53:24 | 3b9cbf31ae | 5.97 | 7.70 | 103.13 | 4393 | not adopted as a baseline (Third Eye / extra camera) |
| Menu_Main\|S2-4min | shombith | 2026-11-23 22:37:15 | f4f6930898 | 11.30 | 15.67 | 226.46 | 298 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | shombith | 2026-11-23 22:41:02 | f4f6930898 | 14.72 | 20.89 | 20.97 | 10656 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameRegatta\|MinigameRegatta | shombith | 2026-11-23 22:56:03 | f4f6930898 | 26.94 | 49.28 | 117.21 | 18392 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-23 23:20:47 | f4f6930898 | 12.78 | 17.07 | 21.71 | 14908 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-11-23 23:22:10 | f4f6930898 | 23.50 | 40.81 | 27.24 | 17688 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameRegatta\|MinigameRegatta | shombith | 2026-11-23 23:24:31 | f4f6930898 | 16.93 | 30.71 | 78.43 | 18643 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | belac | 2026-11-24 09:59:46 | c1a6a69462 | 7.87 | 11.08 | 26.56 | 10878 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | belac | 2026-11-24 10:03:45 | c1a6a69462 | 9.08 | 14.44 | 25.65 | 11552 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): gcKB 16.043190002441406 -> 25.650293350219727 (+60%); marker BehaviourUpdate 1.5177 -> 2.9541 ms/frame (+95%); marker Inl_UniversalRenderTotal 1.6261 -> 2.2793 ms/frame (+40%) |
| Menu_Main\|S2-4min | shombith | 2026-11-24 17:31:17 | 1eac45dfff | 10.69 | 14.89 | 18.08 | 6097 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | shombith | 2026-11-24 17:35:17 | 1eac45dfff | 10.65 | 15.82 | 18.27 | 6097 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | shombith | 2026-11-25 06:03:43 | 92b8a83323 | 13.17 | 20.46 | 20.27 | 41482 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Ourobor | shombith | 2026-11-25 06:07:43 | 92b8a83323 | 13.01 | 17.24 | 21.50 | 43599 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-25 09:43:20 | c6d0470c02 | 4.37 | 18.90 | 136.41 | 11411 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 136.4090576171875 (+62%); marker BehaviourUpdate 1.2185 -> 1.9142 ms/frame (+57%); marker LateBehaviourUpdate 0.3973 -> 0.7113 ms/frame (+79%); marker CoroutinesDelayedCalls 0.1813 -> 0.4711 ms/frame (+160%); marker LightFauna.Tick.PrismScan 0.13 -> 0.3302 ms/frame (+154%) |
| MinigamePerchRun\|MinigamePerchRun | belac | 2026-11-25 11:48:30 | 79adc2eacf | 4.33 | 10.91 | 61.97 | 3121 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | owner | 2026-11-25 19:08:08 | 3b4335a077 | 65.47 | 120.95 | 154.56 | 35390 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slower | owner | 2026-11-25 19:13:39 | 3b4335a077 | 354.11 | 450.20 | 1365.99 | 73593 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-25 19:28:07 | 3b4335a077 | 40.81 | 31.39 | 66.70 | 5536 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-25 20:20:40 | 3b4335a077 | 41.29 | 69.47 | 386.89 | 7425 | not adopted as a baseline (frame cap active) |
| MinigameJoust_Gameplay\|MinigameJoust_Gameplay | owner | 2026-11-25 20:24:29 | 3b4335a077 | 17.44 | 35.96 | 208.08 | 12255 | not adopted as a baseline (frame cap active) |
| MinigamePerchRun\|Menu_Main-slow | shombith | 2026-11-26 01:13:25 | 79adc2eacf | 17.22 | 15.77 | 73.33 | 94 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigamePerchRun\|MinigamePerchRun | shombith | 2026-11-26 01:15:01 | 79adc2eacf | 9.85 | 14.07 | 51.55 | 2325 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-4min | shombith | 2026-11-26 01:23:05 | 79adc2eacf | 14.61 | 24.23 | 43.19 | 13448 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | shombith | 2026-11-26 01:27:04 | 79adc2eacf | 11.84 | 16.47 | 39.09 | 14749 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-26 02:56:04 | 0a537d3786 | 20.89 | 28.22 | 47.02 | 30970 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-26 07:20:22 | c6d0470c02 | 4.67 | 17.29 | 168.12 | 11256 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 168.12294006347656 (+100%); marker BehaviourUpdate 1.2185 -> 1.6914 ms/frame (+39%); marker CoroutinesDelayedCalls 0.1813 -> 0.5305 ms/frame (+193%); marker LightFauna.Tick.PrismScan 0.13 -> 0.4052 ms/frame (+212%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-26 07:35:31 | 0b161b0e22 | 4.01 | 17.16 | 181.32 | 10697 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 181.32281494140625 (+116%) |
| Menu_Main\|S2-4min | belac | 2026-11-26 13:38:08 | 0b161b0e22 | 6.09 | 11.62 | 29.39 | 9659 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-26 14:32:53 | abe264f9ff | 7.83 | 12.22 | 18.03 | 13863 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-26 14:36:52 | abe264f9ff | 7.73 | 11.54 | 19.47 | 21318 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.5177 -> 2.0691 ms/frame (+36%) |
| Voyage\|Voyage | shombith | 2026-11-27 01:45:49 | 325ab7685c | 16.50 | 22.03 | 36.40 | 32227 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-27 03:18:42 | 0ca9f3854a | 24.50 | 37.99 | 76909.33 | 34866 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | belac | 2026-11-27 09:43:49 | 1d24d23c13 | 7.55 | 10.60 | 19.85 | 12620 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-27 09:47:49 | 1d24d23c13 | 7.86 | 11.62 | 18.89 | 14118 | improved (WARN contaminated: frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-27 10:57:49 | 106b6212ab | 6.89 | 11.91 | 23.53 | 13313 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-27 11:01:50 | 106b6212ab | 7.51 | 12.05 | 20.03 | 14404 | improved (WARN contaminated: frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-29 02:48:11 | 2a43cefe49 | 13.02 | 18.89 | 45.96 | 27453 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-11-29 02:50:19 | - | 3032.40 | 21080.06 | 765.59 | 47361 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-29 04:10:40 | 3982937a15 | 27.55 | 50.38 | 45.18 | 40449 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-29 04:34:07 | 6bf9f093fc | 22.83 | 41.60 | 139.96 | 41253 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-29 20:29:33 | 15092b656b | 18.16 | 24.77 | 38.38 | 27496 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-29 21:45:00 | ddc8a4ea44 | 16.84 | 26.03 | 31.75 | 20920 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-11-29 21:53:45 | ddc8a4ea44 | 42.96 | 64.03 | 72.52 | 80215 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | owner | 2026-11-30 00:20:46 | c054d024e3 | 92.93 | 181.51 | 556.91 | 56711 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slower | owner | 2026-11-30 00:22:06 | - | 162.10 | 254.42 | 276.44 | 71026 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-11-30 00:41:02 | c054d024e3 | 795.12 | 5139.38 | 27966.32 | 1024 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-11-30 02:27:18 | 9eac2f7a3b | 30.48 | 31.93 | 49.21 | 6610 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-30 02:28:27 | 9eac2f7a3b | 12.11 | 15.28 | 20.76 | 8027 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-30 04:29:30 | 6f62f3c7c9 | 15.42 | 22.24 | 35.90 | 11379 | not adopted as a baseline (frame cap active) |
| Voyage\|S2 | shombith | 2026-11-30 04:33:32 | 6f62f3c7c9 | 15.51 | 21.79 | 164.44 | 294 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-30 04:35:13 | 6f62f3c7c9 | 28.71 | 64.63 | 83.60 | 24023 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Voyage-slow | shombith | 2026-11-30 04:35:54 | 6f62f3c7c9 | 72.48 | 199.81 | 766.28 | 4916 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-30 05:04:11 | 56210dd034 | 12.31 | 18.01 | 21.71 | 12702 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-30 05:06:52 | 56210dd034 | 22.17 | 29.97 | 48.46 | 29042 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-30 11:43:38 | 84cb271c84 | 7.09 | 9.91 | 19.66 | 11117 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-30 11:47:38 | 84cb271c84 | 13.50 | 13.81 | 22.76 | 14886 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 9.977770805358887 -> 13.502775192260742 (+35%); gcKB 16.043190002441406 -> 22.76456069946289 (+42%); marker PlayerLoop 9.9664 -> 13.4773 ms/frame (+35%); marker BehaviourUpdate 1.5177 -> 2.8564 ms/frame (+88%); marker Inl_UniversalRenderTotal 1.6261 -> 2.3321 ms/frame (+43%) |
| Menu_Main\|S2-4min | belac | 2026-11-30 11:54:41 | 84cb271c84 | 7.69 | 11.45 | 19.83 | 12001 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-11-30 15:09:00 | 84cb271c84 | 19.72 | 16.89 | 36.39 | 13126 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-11-30 15:13:20 | 84cb271c84 | 11.62 | 16.30 | 34.59 | 13366 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-11-30 15:21:50 | 84cb271c84 | 10.11 | 18.01 | 19.17 | 21187 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): p95Ms 14.783503532409668 -> 18.011898040771484 (+22%); marker BehaviourUpdate 1.5177 -> 2.3163 ms/frame (+53%); marker CoroutinesDelayedCalls 0.0084 -> 0.6864 ms/frame (+8071%); marker LightFauna.Feed 0.0085 -> 0.3168 ms/frame (+3627%) |
| Menu_Main\|S2-4min | belac | 2026-11-30 16:25:25 | 5d215267e1 | 12.33 | 14.57 | 18.35 | 8594 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Thresher Time 1 | belac | 2026-11-30 16:29:26 | 5d215267e1 | 11.30 | 15.91 | 25.64 | 10549 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSpearline\|MinigameSpearline | belac | 2026-11-30 16:31:14 | 5d215267e1 | 8.19 | 12.68 | 25.57 | 19846 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | gradi | 2026-11-30 19:22:22 | d194207375 | 16.17 | 25.90 | 273.46 | 17227 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | gradi | 2026-11-30 19:22:43 | d194207375 | 11.38 | 23.09 | 211.93 | 17526 | not adopted as a baseline (frame cap active) |
| Menu_Main\|? | gradi | 2026-11-30 19:27:25 | - | 18.39 | 31.10 | 38.74 | 19709 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | gradi | 2026-11-30 19:28:39 | d194207375 | 65.33 | 668.13 | 536.24 | 20425 | not adopted as a baseline (frame cap active) |
| MinigameSpearline\|MinigameSpearline | gradi | 2026-11-30 19:31:44 | d194207375 | 11.00 | 22.76 | 221.78 | 13403 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | shombith | 2026-12-01 00:31:51 | c9fd7f18bc | 11.95 | 18.59 | 20.29 | 6810 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | shombith | 2026-12-01 00:35:54 | c9fd7f18bc | 20.65 | 20.20 | 25.64 | 9007 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-12-01 00:36:35 | c9fd7f18bc | 20.80 | 38.05 | 85.15 | 41416 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-01 10:55:26 | cc9d654828 | 6.98 | 11.63 | 23.44 | 13051 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-12-01 10:59:27 | cc9d654828 | 8.10 | 12.57 | 20.45 | 18516 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): gcKB 16.043190002441406 -> 20.45319366455078 (+27%) |
| Voyage\|Voyage | ashle | 2026-12-01 12:12:02 | f01b4acd7f | 13.96 | 21.10 | 40.11 | 31406 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | ashle | 2026-12-01 12:32:07 | f01b4acd7f | 8.51 | 21.05 | 177.44 | 410 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyTime\|MinigameScarabRally | belac | 2026-12-01 15:59:02 | 9df939b50c | 7.45 | 11.94 | 74.21 | 2584 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyTime\|MinigameGrizzlyTime | belac | 2026-12-01 16:00:45 | 9df939b50c | 4.71 | 11.06 | 56.02 | 4455 | not adopted as a baseline (frame cap active) |
| MinigameLanternRun\|MinigameLanternRun | belac | 2026-12-01 16:04:44 | 9df939b50c | 6.20 | 11.15 | 37.51 | 4055 | not adopted as a baseline (frame cap active) |
| MinigameSerpentHood\|MinigameSerpentHood | belac | 2026-12-01 16:12:24 | 9df939b50c | 7.00 | 21.41 | 39.20 | 16587 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-01 22:40:22 | 4cfeb32dd1 | 37.61 | 62.90 | 181.90 | 35985 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-01 22:42:19 | 4cfeb32dd1 | 48.50 | 107.84 | 146.98 | 55569 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameBreakwater-slower | owner | 2026-12-02 00:35:38 | 430b3b1b9f | 149.06 | 787.20 | 296.39 | 1525 | invalid: not compared - ERROR  on battery, and the main thread waited 65 ms a frame (50% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameSirocco\|MinigameSirocco-slow | owner | 2026-12-02 00:37:19 | 430b3b1b9f | 71.21 | 209.52 | 781.97 | 5831 | invalid: not compared - ERROR  on battery, and the main thread waited 67 ms a frame (47% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameSirocco\|MinigameSirocco | owner | 2026-12-02 00:38:09 | 430b3b1b9f | 67.34 | 190.51 | 169.28 | 9523 | invalid: not compared - ERROR  on battery, and the main thread waited 65 ms a frame (43% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|S2-4min | owner | 2026-12-02 00:53:58 | 430b3b1b9f | 17.37 | 23.14 | 24.60 | 13703 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-02 11:56:20 | 0dc90af274 | 10.17 | 20.00 | 19.31 | 11787 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-02 12:00:20 | 0dc90af274 | 10.79 | 18.34 | 19.73 | 14207 | REGRESSION (WARN contaminated: frame cap active): p95Ms 14.783503532409668 -> 18.341899871826172 (+24%); marker BehaviourUpdate 1.5177 -> 2.946 ms/frame (+94%) |
| Menu_Main\|S2-4min | belac | 2026-12-02 12:50:58 | f9d6591120 | 15.56 | 23.65 | 31.70 | 18430 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameHedgerow\|MinigameHedgerow | belac | 2026-12-02 13:00:55 | f9d6591120 | 44.05 | 97.64 | 90.77 | 22706 | not adopted as a baseline (frame cap active) |
| Maelstrom\|SkimRace | belac | 2026-12-02 13:03:41 | f9d6591120 | 6.96 | 13.31 | 45.66 | 1347 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameBreakwater | belac | 2026-12-02 13:05:38 | f9d6591120 | 5.86 | 11.16 | 69.14 | 1388 | not adopted as a baseline (frame cap active) |
| MinigameWaystation\|MinigameWaystation | belac | 2026-12-02 13:07:52 | f9d6591120 | 4.52 | 11.33 | 39.55 | 2496 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 0.6375 -> 0.9653 ms/frame (+51%) |
| Menu_Main\|S2-4min | belac | 2026-12-02 16:36:42 | 45bc6a36cf | 6.50 | 11.55 | 25.59 | 12607 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | gradi | 2026-12-02 18:32:52 | 607eec5a0b | 6.49 | 21.13 | 249.62 | 13858 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | gradi | 2026-12-02 18:36:52 | 607eec5a0b | 7.29 | 21.39 | 261.08 | 18845 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | gradi | 2026-12-02 19:33:53 | 68c4924c5e | 8.64 | 22.01 | 91.09 | 13258 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | gradi | 2026-12-02 19:39:11 | 68c4924c5e | 6.48 | 21.44 | 182.24 | 12009 | not adopted as a baseline (frame cap active) |
| Maelstrom\|SkimRace-debug | yskha | 2026-12-03 02:33:38 | - | 10.60 | 18.34 | 69.25 | 641 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Maelstrom\|MinigameBreakwater-debug | yskha | 2026-12-03 02:35:36 | - | 10.04 | 18.39 | 56.00 | 872 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameWaystation\|MinigameWaystation-debug | yskha | 2026-12-03 02:37:49 | - | 9.06 | 18.67 | 30.92 | 2040 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameDogFight\|MinigameDogFight | shombith | 2026-12-03 04:57:56 | 607eec5a0b | 9.64 | 15.73 | 20.95 | 10090 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime-debug | yskha | 2026-12-03 04:58:36 | - | 14.38 | 21.62 | 30.81 | 18127 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | shombith | 2026-12-03 05:12:06 | a52fb90b0d | 10.36 | 15.54 | 17.98 | 5189 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameWarpline\|MinigameWarpline-debug | yskha | 2026-12-03 05:16:03 | - | 21.61 | 34.51 | 36.58 | 6624 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Garland | shombith | 2026-12-03 05:16:06 | a52fb90b0d | 10.52 | 15.57 | 18.23 | 5189 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameWarpline\|MinigameWarpline-debug | yskha | 2026-12-03 06:52:23 | - | 19.53 | 31.72 | 26.05 | 5546 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | belac | 2026-12-03 10:07:39 | ee148dcc13 | 6.97 | 11.40 | 23.82 | 8606 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | belac | 2026-12-03 10:10:39 | ee148dcc13 | 6.60 | 11.58 | 25.19 | 13416 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-03 10:14:39 | ee148dcc13 | 7.40 | 11.71 | 21.37 | 19071 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.373828887939453 (+33%) |
| Menu_Main\|S2-1min | belac | 2026-12-03 11:54:06 | d4042aa6a0 | 10.44 | 15.15 | 20.52 | 7486 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-03 11:57:05 | d4042aa6a0 | 8.08 | 11.24 | 20.30 | 10630 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-03 12:01:07 | d4042aa6a0 | 13.42 | 20.20 | 22.04 | 19817 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): cpuBusyMs 9.977770805358887 -> 13.42413330078125 (+35%); p95Ms 14.783503532409668 -> 20.20009994506836 (+37%); gcKB 16.043190002441406 -> 22.044864654541016 (+37%); marker PlayerLoop 9.9664 -> 13.3995 ms/frame (+34%); marker LateBehaviourUpdate 1.7345 -> 2.5905 ms/frame (+49%); marker BehaviourUpdate 1.5177 -> 2.3282 ms/frame (+53%); marker Inl_UniversalRenderTotal 1.6261 -> 2.2108 ms/frame (+36%); marker BlackHole.Tick 0.0078 -> 0.6815 ms/frame (+8637%); marker BlackHole.Field 0.002 -> 0.661 ms/frame (+32950%); marker CoroutinesDelayedCalls 0.0084 -> 0.6003 ms/frame (+7046%); marker LightFauna.Feed 0.0085 -> 0.2838 ms/frame (+3239%) |
| MinigameSlingshot\|MinigameSlingshot | belac | 2026-12-03 12:21:03 | d4042aa6a0 | 6.49 | 11.46 | 29.91 | 4660 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-03 14:15:21 | f0f93cd73a | 14.29 | 40.02 | 75.50 | 8002 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-03 14:30:00 | - | 34.78 | 39.22 | 31.53 | 8433 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-03 14:33:04 | f0f93cd73a | 7.25 | 11.71 | 25.18 | 7927 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-03 14:36:05 | f0f93cd73a | 7.30 | 11.74 | 24.65 | 9079 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-03 14:40:12 | f0f93cd73a | 43.26 | 50.67 | 106.88 | 9293 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 9.977770805358887 -> 43.258846282958984 (+334%); p95Ms 14.783503532409668 -> 50.670894622802734 (+243%); gcKB 16.043190002441406 -> 106.87527465820312 (+566%); marker PlayerLoop 9.9664 -> 43.0812 ms/frame (+332%); marker BehaviourUpdate 1.5177 -> 32.6898 ms/frame (+2054%); marker LateBehaviourUpdate 1.7345 -> 3.415 ms/frame (+97%); marker Inl_UniversalRenderTotal 1.6261 -> 2.2808 ms/frame (+40%); marker CoroutinesDelayedCalls 0.0084 -> 0.4311 ms/frame (+5032%) |
| Menu_Main\|S2-1min | belac | 2026-12-03 14:54:06 | f0f93cd73a | 7.67 | 11.65 | 22.52 | 8444 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-03 14:58:29 | f0f93cd73a | 39.88 | 44.33 | 33.36 | 9939 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-4min | belac | 2026-12-03 15:01:23 | f0f93cd73a | 7.46 | 11.84 | 24.30 | 13718 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-03 15:05:22 | f0f93cd73a | 8.41 | 12.14 | 20.89 | 17436 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 20.894865036010742 (+30%); marker BehaviourUpdate 1.5177 -> 2.5265 ms/frame (+66%) |
| Menu_Main\|S2-1min | belac | 2026-12-03 15:33:47 | 8411a2ee64 | 7.09 | 11.32 | 21.64 | 8998 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | belac | 2026-12-03 15:55:45 | 8411a2ee64 | 7.89 | 11.10 | 23.79 | 9794 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-03 15:58:46 | 8411a2ee64 | 9.94 | 11.60 | 42.96 | 5490 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | ashle | 2026-12-03 16:00:49 | cc9d654828 | 18.31 | 24.70 | 28.94 | 13297 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | belac | 2026-12-03 16:02:44 | 8411a2ee64 | 9.22 | 19.97 | 21.34 | 18370 | REGRESSION (WARN contaminated: frame cap active): p95Ms 14.783503532409668 -> 19.97140121459961 (+35%); gcKB 16.043190002441406 -> 21.337703704833984 (+33%); marker BehaviourUpdate 1.5177 -> 2.397 ms/frame (+58%); marker CoroutinesDelayedCalls 0.0084 -> 0.6502 ms/frame (+7640%); marker LightFauna.Feed 0.0085 -> 0.4143 ms/frame (+4774%) |
| MinigameThresherTime\|MinigameThresherTime | belac | 2026-12-03 16:58:44 | 8411a2ee64 | 7.52 | 11.37 | 27.39 | 21004 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | gradi | 2026-12-03 18:10:45 | 503f456440 | 7.07 | 22.03 | 255.42 | 7814 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | gradi | 2026-12-03 18:13:44 | 503f456440 | 5.76 | 20.95 | 289.70 | 13165 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | gradi | 2026-12-03 18:17:45 | 503f456440 | 7.76 | 21.71 | 269.10 | 18460 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSlingshot\|MinigameSlingshot-debug | yskha | 2026-12-03 18:47:38 | - | 8.93 | 18.81 | 36.59 | 2161 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | gradi | 2026-12-03 19:06:51 | 8411a2ee64 | 9.99 | 25.33 | 304.20 | 21914 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | gradi | 2026-12-03 19:10:52 | 8411a2ee64 | 8.45 | 21.99 | 298.06 | 23275 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | gradi | 2026-12-03 19:12:16 | 8411a2ee64 | 15.51 | 18.30 | 146.83 | 4933 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime | gradi | 2026-12-03 19:58:41 | 8411a2ee64 | 5.43 | 18.37 | 362.23 | 18999 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Voyage-slow | owner | 2026-12-04 00:53:22 | c415063b26 | 119.85 | 1578.85 | 3396.91 | 1318 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-12-04 00:57:32 | c415063b26 | 10.69 | 28.84 | 216.68 | 14718 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-12-04 01:10:43 | c415063b26 | 14.16 | 31.62 | 220.46 | 14037 | not adopted as a baseline (frame cap active) |
| MinigameRegatta\|MinigameRegatta | owner | 2026-12-04 01:18:00 | c415063b26 | 6.43 | 27.18 | 256.89 | 792 | REGRESSION (WARN contaminated: frame cap active): gcKB 38.86630630493164 -> 256.88568115234375 (+561%); marker UniTaskLoopRunnerPreLateUpdate 0.0011 -> 0.5339 ms/frame (+48436%); marker CoroutinesDelayedCalls 0.1523 -> 0.3913 ms/frame (+157%) |
| MinigameSlingshot\|MinigameSlingshot-debug | yskha | 2026-12-04 01:51:07 | - | 13.78 | 21.06 | 26.31 | 3919 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage | shombith | 2026-12-04 02:17:46 | 726d36e836 | 22.65 | 29.35 | 56.47 | 20811 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-04 04:30:08 | 81f276416b | 50.66 | 70.73 | 167.75 | 44976 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-04 04:30:46 | 81f276416b | 46.88 | 76.09 | 238.58 | 57999 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-04 05:01:35 | a040890cbb | 9.97 | 15.75 | 62.25 | 5215 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min-debug | yskha | 2026-12-04 05:09:17 | - | 11.13 | 19.07 | 24.25 | 10736 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | yskha | 2026-12-04 05:13:18 | - | 15.24 | 21.94 | 24.00 | 14797 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | yskha | 2026-12-04 05:25:20 | - | 14.51 | 19.52 | 36.52 | 8498 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | yskha | 2026-12-04 05:28:20 | - | 16.32 | 25.42 | 24.19 | 14775 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | yskha | 2026-12-04 05:32:26 | - | 19.52 | 19.29 | 45.45 | 4755 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow | shombith | 2026-12-04 05:37:24 | 8411a2ee64 | 51.84 | 36.28 | 2180.93 | 325 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-12-04 05:38:35 | 8411a2ee64 | 13.47 | 18.42 | 637.48 | 9421 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | shombith | 2026-12-04 05:42:23 | 8411a2ee64 | 12.64 | 17.28 | 613.88 | 5452 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameSerpentTime | shombith | 2026-12-04 05:49:07 | 8411a2ee64 | 19.54 | 19.98 | 1184.06 | 2782 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-12-04 05:51:00 | 8411a2ee64 | 26.24 | 32.32 | 1922.28 | 6135 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyTime\|MinigameGrizzlyTime | shombith | 2026-12-04 06:00:25 | 8411a2ee64 | 9.55 | 16.08 | 1445.86 | 4128 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-04 06:02:17 | - | 16.60 | 40.57 | 3230.73 | 7345 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameRedline\|MinigameRedline | shombith | 2026-12-04 06:09:02 | 8411a2ee64 | 16.68 | 28.13 | 2918.80 | 25569 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyTime\|MinigameGrizzlyTime | shombith | 2026-12-04 06:12:21 | 8411a2ee64 | 9.45 | 23.06 | 1995.29 | 3758 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-04 06:17:19 | 8411a2ee64 | 15.46 | 24.31 | 2943.47 | 9964 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-12-04 06:18:23 | - | 418.10 | 320.21 | 85899.23 | 456 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameThresherTime\|MinigameThresherTime-debug | yskha | 2026-12-04 06:28:41 | - | 14.94 | 21.72 | 32.77 | 17619 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameRedline\|MinigameRedline-debug | yskha | 2026-12-04 06:31:19 | - | 16.68 | 28.50 | 57.33 | 26525 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | belac | 2026-12-04 10:34:55 | e67e759a3c | 11.30 | 14.25 | 20.76 | 12357 | not adopted as a baseline (frame cap active) |
| MinigameFriction\|S2 | belac | 2026-12-04 10:38:53 | e67e759a3c | 13.92 | 14.46 | 111.46 | 625 | not adopted as a baseline (frame cap active) |
| MinigameFriction\|MinigameFriction | belac | 2026-12-04 10:42:02 | e67e759a3c | 5.98 | 11.80 | 45.55 | 11537 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-04 14:25:37 | f0f93cd73a | 6.91 | 11.64 | 28.32 | 8198 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-04 14:28:38 | f0f93cd73a | 7.85 | 11.55 | 22.26 | 11895 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-04 14:32:38 | f0f93cd73a | 7.97 | 11.97 | 24.39 | 19642 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 24.393739700317383 (+52%); marker BehaviourUpdate 1.5177 -> 2.4215 ms/frame (+60%); marker CoroutinesDelayedCalls 0.0084 -> 0.2939 ms/frame (+3399%) |
| Menu_Main\|MinigameScarabScramble | ashle | 2026-12-04 14:59:55 | cc9d654828 | 23.97 | 29.16 | 339.19 | 4746 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-04 15:06:18 | 1580e3657c | 7.29 | 11.77 | 28.08 | 8047 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-04 15:09:19 | 1580e3657c | 8.11 | 12.74 | 24.27 | 15313 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | gradi | 2026-12-04 17:30:48 | 3f12138320 | 10.30 | 24.98 | 316.68 | 8003 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | gradi | 2026-12-04 17:33:46 | 3f12138320 | 9.49 | 22.03 | 283.27 | 13991 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | gradi | 2026-12-04 17:37:45 | 3f12138320 | 5.95 | 21.54 | 324.22 | 17582 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-04 17:56:18 | - | 9.32 | 22.07 | 71.19 | 8937 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-04 17:59:17 | - | 14.79 | 23.54 | 41.93 | 14805 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameThresherTime\|MinigameThresherTime-debug | gradi | 2026-12-04 18:02:43 | - | 10.12 | 22.04 | 61.93 | 15612 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | belac | 2026-12-05 10:59:50 | e8cb80dbd6 | 31.99 | 37.73 | 52.98 | 8324 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-05 11:02:46 | e8cb80dbd6 | 7.71 | 11.90 | 23.04 | 14583 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-05 11:22:34 | a167109b56 | 7.44 | 11.06 | 19.46 | 7567 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-05 11:25:34 | a167109b56 | 9.83 | 20.07 | 23.21 | 14392 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-05 11:29:34 | a167109b56 | 8.59 | 12.47 | 19.52 | 20675 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 1.5177 -> 2.1752 ms/frame (+43%); marker CoroutinesDelayedCalls 0.0084 -> 0.2312 ms/frame (+2652%) |
| MinigameGorge\|MinigameGorge | belac | 2026-12-05 12:19:04 | 5469d59898 | 5.10 | 11.18 | 48.59 | 2695 | not adopted as a baseline (frame cap active) |
| MinigameIceShelf\|MinigameIceShelf | belac | 2026-12-05 12:21:56 | 5469d59898 | 6.25 | 11.49 | 30.29 | 2645 | not adopted as a baseline (frame cap active) |
| MinigameDenBuilder\|MinigameDenBuilder | belac | 2026-12-05 12:24:47 | 5469d59898 | 6.07 | 11.78 | 37.50 | 1885 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-05 14:39:46 | 797b063df5 | 375.50 | 401.51 | 334.79 | 4717 | invalid: not compared - ERROR  on battery, and the main thread waited 139 ms a frame (45% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Maelstrom\|Maelstrom-slow | owner | 2026-12-05 14:40:40 | 797b063df5 | 122.63 | 330.41 | 246.39 | 193 | invalid: not compared - ERROR  on battery, and the main thread waited 162 ms a frame (78% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameFulmen\|MinigameFulmen-slow | owner | 2026-12-05 14:42:45 | 797b063df5 | 158.68 | 400.99 | 2334.93 | 1203 | invalid: not compared - ERROR  on battery, and the main thread waited 263 ms a frame (66% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameFulmen\|MinigameFulmen | owner | 2026-12-05 14:44:25 | 797b063df5 | 340.03 | 401.41 | 200.14 | 3728 | invalid: not compared - ERROR  on battery, and the main thread waited 317 ms a frame (80% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-05 14:47:48 | 797b063df5 | 104.05 | 400.44 | 88.16 | 5479 | invalid: not compared - ERROR  on battery, and the main thread waited 105 ms a frame (54% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|S2-1min | owner | 2026-12-05 14:48:42 | 797b063df5 | 158.26 | 561.73 | 97.56 | 6886 | invalid: not compared - ERROR  on battery, and the main thread waited 80 ms a frame (51% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameDustup\|MinigameDustup-debug | gradi | 2026-12-05 15:43:09 | - | 15.98 | 29.68 | 24.99 | 27591 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSnap\|MinigameSnap-debug | gradi | 2026-12-05 15:49:25 | - | 7.96 | 21.26 | 81.80 | 26145 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSnap\|MinigameSnap | owner | 2026-12-05 15:49:47 | 8191f62d0e | 21.40 | 38.54 | 267.27 | 2344 | invalid: not compared - ERROR  on battery, and the main thread waited 53 ms a frame (61% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|S2-1min | owner | 2026-12-05 16:20:05 | 8191f62d0e | 46.10 | 41.83 | 69.55 | 4740 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-05 16:21:54 | 8191f62d0e | 24.38 | 40.73 | 251.89 | 5280 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-12-05 16:23:03 | 8191f62d0e | 14.03 | 22.63 | 200.49 | 9830 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | owner | 2026-12-05 16:27:05 | 8191f62d0e | 39.53 | 93.71 | 41.76 | 20298 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 39.525146484375 (+282%); p95Ms 22.80489730834961 -> 93.70759582519531 (+311%); marker PlayerLoop 12.32 -> 38.8819 ms/frame (+216%); marker BehaviourUpdate 1.7693 -> 7.6973 ms/frame (+335%); marker Inl_UniversalRenderTotal 2.0078 -> 5.212 ms/frame (+160%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 4.8076 ms/frame (+36%); marker CoroutinesDelayedCalls 0.1594 -> 4.1313 ms/frame (+2492%); marker LateBehaviourUpdate 0.8621 -> 3.8953 ms/frame (+352%); marker LightFauna.Tick.PrismScan 0.0977 -> 3.5311 ms/frame (+3514%); marker BlackHole.Tick 0.0116 -> 1.8155 ms/frame (+15551%); marker LightFauna.Feed 0.0298 -> 1.7359 ms/frame (+5725%); marker BlackHole.Field 0.0028 -> 1.721 ms/frame (+61364%); marker Physics.Simulate 0.0989 -> 0.7466 ms/frame (+655%); marker Animators.Update 0.3682 -> 0.7281 ms/frame (+98%); marker LOD.Sweep 0.0233 -> 0.352 ms/frame (+1411%) |
| MinigameSnap\|MinigameSnap | yskha | 2026-12-06 02:19:31 | a167109b56 | 5.99 | 17.60 | 103.67 | 2262 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-1min | belac | 2026-12-07 12:11:39 | 6b30a4c918 | 6.22 | 11.50 | 31.32 | 8603 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-07 12:14:39 | 6b30a4c918 | 6.53 | 11.54 | 26.62 | 13858 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-07 12:18:39 | 6b30a4c918 | 8.07 | 12.89 | 20.81 | 20486 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 20.813695907592773 (+30%); marker CoroutinesDelayedCalls 0.0084 -> 0.2945 ms/frame (+3406%) |
| Menu_Main\|S2-1min | belac | 2026-12-07 14:03:57 | 75421943c9 | 6.55 | 11.53 | 26.25 | 8587 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-07 14:06:56 | 75421943c9 | 6.39 | 11.52 | 26.46 | 13495 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-07 14:10:57 | 75421943c9 | 7.83 | 12.01 | 20.55 | 16838 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 20.54738426208496 (+28%); marker CoroutinesDelayedCalls 0.0084 -> 0.2222 ms/frame (+2545%) |
| Menu_Main\|S2-4min | belac | 2026-12-07 16:01:51 | 75421943c9 | 8.85 | 13.17 | 20.67 | 18859 | not adopted as a baseline (frame cap active) |
| MinigameSerpentHood\|MinigameSerpentHood | belac | 2026-12-07 16:06:30 | 75421943c9 | 3.44 | 10.78 | 63.92 | 7864 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameUndertow\|MinigameUndertow | belac | 2026-12-07 16:20:11 | 75421943c9 | 9.93 | 14.90 | 23.94 | 16889 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-07 17:54:08 | - | 10.49 | 22.20 | 57.65 | 8324 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-07 17:57:08 | - | 13.36 | 24.28 | 43.44 | 14093 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|MinigameSerpentHood-debug | gradi | 2026-12-07 17:59:23 | - | 28.31 | 47.11 | 398.19 | 7870 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-07 18:07:33 | - | 18.32 | 26.74 | 24.65 | 24754 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameUndertow\|MinigameUndertow-debug | gradi | 2026-12-07 18:33:00 | - | 12.53 | 22.09 | 47.65 | 15875 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-07 19:00:28 | - | 11.23 | 22.17 | 53.95 | 8658 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-07 19:03:28 | - | 18.28 | 36.97 | 32.08 | 19551 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSerpentHood\|MinigameSerpentHood-debug | gradi | 2026-12-07 19:06:33 | - | 5.47 | 17.68 | 97.49 | 7810 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameUndertow\|MinigameUndertow-debug | gradi | 2026-12-07 19:20:09 | - | 11.71 | 22.56 | 47.21 | 16975 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-07 22:56:09 | 60b3de675c | 379.88 | 401.11 | 3383.07 | 5241 | invalid: not compared - ERROR  on battery, and the main thread waited 74 ms a frame (52% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|S2-1min | owner | 2026-12-07 22:56:49 | 60b3de675c | 48.68 | 123.36 | 369.05 | 6941 | invalid: not compared - ERROR  on battery, and the main thread waited 42 ms a frame (43% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-07 23:28:14 | 60b3de675c | 59.06 | 157.30 | 49.13 | 14873 | invalid: not compared - ERROR  on battery, and the main thread waited 14 ms a frame (23% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|S2-4min | owner | 2026-12-07 23:31:58 | 60b3de675c | 48.47 | 123.03 | 635.67 | 17810 | invalid: not compared - ERROR  on battery, and the main thread waited 91 ms a frame (57% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|Garland | owner | 2026-12-07 23:36:01 | 60b3de675c | 98.92 | 308.18 | 997.57 | 19376 | invalid: not compared - ERROR  on battery, and the main thread waited 80 ms a frame (49% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameWildlifeLiberation\|MinigameWildlifeLiberation-slow | owner | 2026-12-08 00:12:54 | 60b3de675c | 106.99 | 162.73 | 106.86 | 13672 | not adopted as a baseline (frame cap active) |
| MinigameWildlifeLiberation\|S5 | owner | 2026-12-08 00:14:16 | 60b3de675c | 14.84 | 37.25 | 224.19 | 16315 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage-slow | owner | 2026-12-08 00:49:04 | 60b3de675c | 95.65 | 253.35 | 56.74 | 25880 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | owner | 2026-12-08 00:50:12 | 60b3de675c | 317.95 | 519.04 | 402.74 | 29485 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage-slower | owner | 2026-12-08 00:51:10 | 60b3de675c | 249.88 | 532.47 | 92.61 | 30832 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-12-08 01:16:17 | e84f008646 | 29.33 | 55.40 | 125.01 | 50621 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-08 01:22:06 | e84f008646 | 46.33 | 74.75 | 178.99 | 82227 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-08 03:13:45 | 0f4dbb3775 | 30.72 | 52.36 | 79.24 | 46287 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-08 03:14:59 | 0f4dbb3775 | 56.83 | 120.11 | 157.43 | 65894 | not adopted as a baseline (frame cap active) |
| MinigameKelpwood\|MinigameKelpwood | belac | 2026-12-08 12:07:48 | 7bf311c346 | 7.05 | 10.87 | 34.06 | 3427 | not adopted as a baseline (frame cap active) |
| MinigameTapestry\|MinigameTapestry | belac | 2026-12-08 12:14:09 | 7bf311c346 | 6.29 | 10.90 | 45.00 | 2131 | not adopted as a baseline (frame cap active) |
| MinigameGlasshouse\|MinigameGlasshouse | belac | 2026-12-08 12:16:50 | 7bf311c346 | 6.52 | 11.76 | 34.51 | 4301 | not adopted as a baseline (frame cap active) |
| MinigameShockfront\|MinigameShockfront | belac | 2026-12-08 12:27:59 | 7bf311c346 | 10.99 | 16.72 | 38.19 | 20400 | not adopted as a baseline (frame cap active) |
| MinigamePodHunt\|MinigamePodHunt | belac | 2026-12-08 12:33:20 | 7bf311c346 | 12.79 | 18.88 | 44.36 | 18445 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameUndertow\|MinigameUndertow | belac | 2026-12-08 12:35:50 | 7bf311c346 | 17.20 | 24.51 | 86.44 | 21609 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-08 14:45:44 | - | 12.91 | 23.95 | 26.06 | 6870 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-08 14:48:43 | - | 19.37 | 33.53 | 34.48 | 18224 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-08 14:49:35 | - | 19.67 | 22.47 | 86.06 | 5680 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | belac | 2026-12-08 14:51:43 | 711f333718 | 6.99 | 11.40 | 34.51 | 9207 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-debug | gradi | 2026-12-08 14:52:44 | - | 13.84 | 23.14 | 39.52 | 12944 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | belac | 2026-12-08 14:54:43 | 711f333718 | 9.07 | 13.78 | 33.48 | 13719 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-08 14:58:43 | 711f333718 | 8.33 | 12.39 | 36.71 | 14449 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 36.708614349365234 (+129%); marker BehaviourUpdate 1.5177 -> 2.0873 ms/frame (+38%); marker CoroutinesDelayedCalls 0.0084 -> 0.2182 ms/frame (+2498%) |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-08 15:02:25 | - | 11.77 | 22.92 | 47.10 | 10138 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-08 15:05:24 | - | 26.23 | 37.41 | 38.26 | 20290 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameKelpwood\|MinigameKelpwood-debug | gradi | 2026-12-08 15:07:42 | - | 9.04 | 21.88 | 74.32 | 2937 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-08 15:09:41 | 711f333718 | 71.13 | 139.66 | 64.72 | 33104 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-08 15:21:20 | 711f333718 | 8.68 | 13.56 | 22.42 | 8805 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigamePodHunt\|MinigamePodHunt-debug | gradi | 2026-12-08 15:33:14 | - | 18.11 | 25.49 | 32.63 | 18245 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameUndertow\|MinigameUndertow-debug | gradi | 2026-12-08 15:35:44 | - | 20.65 | 31.57 | 45.76 | 18767 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameKelpwood\|MinigameKelpwood | shombith | 2026-12-09 01:37:52 | 7bf311c346 | 10.20 | 16.55 | 24.28 | 3442 | not adopted as a baseline (frame cap active) |
| MinigameTapestry\|MinigameTapestry | shombith | 2026-12-09 01:44:14 | 7bf311c346 | 7.93 | 12.36 | 19.58 | 1501 | not adopted as a baseline (frame cap active) |
| MinigameGlasshouse\|MinigameGlasshouse | shombith | 2026-12-09 01:46:55 | 7bf311c346 | 11.07 | 16.37 | 24.20 | 3875 | not adopted as a baseline (frame cap active) |
| MinigameShockfront\|MinigameShockfront | shombith | 2026-12-09 01:58:05 | 7bf311c346 | 17.39 | 26.08 | 23.10 | 19970 | not adopted as a baseline (frame cap active) |
| MinigamePodHunt\|MinigamePodHunt | shombith | 2026-12-09 02:03:25 | 7bf311c346 | 18.95 | 26.35 | 33.48 | 18354 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameUndertow\|MinigameUndertow | shombith | 2026-12-09 02:05:55 | 7bf311c346 | 20.89 | 30.18 | 48.70 | 18851 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-09 03:41:58 | 82e00ab684 | 13.70 | 22.07 | 23.98 | 8482 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-09 06:41:19 | - | 170.29 | 223.95 | 2717.12 | 7674 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-09 06:41:38 | - | 169.39 | 201.74 | 2599.74 | 7912 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-09 06:44:38 | - | 13.63 | 21.28 | 51.38 | 11668 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-09 06:48:38 | - | 172.47 | 185.34 | 2655.21 | 6083 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | belac | 2026-12-09 10:50:57 | bbe6a0caf7 | 6.49 | 11.45 | 32.73 | 8991 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-09 10:53:58 | bbe6a0caf7 | 7.30 | 11.58 | 25.29 | 13343 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-09 10:57:58 | bbe6a0caf7 | 7.54 | 11.64 | 25.28 | 16984 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 25.279918670654297 (+58%); marker BehaviourUpdate 1.5177 -> 2.2011 ms/frame (+45%) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-09 11:00:46 | bbe6a0caf7 | 67.95 | 77.34 | 41.63 | 19425 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-09 11:06:46 | bbe6a0caf7 | 36.63 | 41.07 | 36.16 | 8633 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | belac | 2026-12-09 11:09:40 | bbe6a0caf7 | 8.21 | 12.48 | 21.94 | 13307 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-09 11:13:41 | bbe6a0caf7 | 8.18 | 11.69 | 22.88 | 17307 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 22.880908966064453 (+43%); marker BehaviourUpdate 1.5177 -> 2.351 ms/frame (+55%) |
| Menu_Main\|S2-1min | belac | 2026-12-09 11:16:39 | bbe6a0caf7 | 7.54 | 22.64 | 42.54 | 8514 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | belac | 2026-12-09 11:26:41 | bbe6a0caf7 | 8.79 | 13.67 | 22.62 | 8335 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-09 11:29:41 | bbe6a0caf7 | 9.90 | 15.72 | 21.16 | 12286 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-09 11:33:42 | bbe6a0caf7 | 10.01 | 15.10 | 21.62 | 15952 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.62443733215332 (+35%); marker BehaviourUpdate 1.5177 -> 2.9634 ms/frame (+95%) |
| Menu_Main\|S2-1min | belac | 2026-12-09 14:07:20 | 66399e390c | 8.78 | 13.42 | 21.95 | 9099 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-09 14:17:43 | 66399e390c | 36.33 | 41.71 | 64.10 | 9014 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-09 14:20:36 | 66399e390c | 7.25 | 11.76 | 26.35 | 13532 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-09 14:24:36 | 66399e390c | 8.13 | 12.08 | 23.42 | 17311 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 23.41988754272461 (+46%); marker BehaviourUpdate 1.5177 -> 2.4126 ms/frame (+59%) |
| Menu_Main\|S2-1min | belac | 2026-12-09 14:52:03 | 66399e390c | 7.43 | 11.66 | 25.17 | 8844 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-09 14:54:59 | - | 7.88 | 11.57 | 23.06 | 13632 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-09 15:03:25 | 66399e390c | 29.63 | 38.92 | 40.48 | 8811 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-09 15:06:19 | 66399e390c | 6.78 | 11.67 | 27.74 | 12650 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-09 15:17:24 | 5c42c5c2df | 20.78 | 37.18 | 232.75 | 7842 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-09 15:20:26 | 5c42c5c2df | 47.49 | 56.94 | 31.54 | 13100 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-09 15:21:04 | 5c42c5c2df | 48.72 | 53.01 | 29.22 | 13451 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-09 16:06:14 | - | 11.41 | 22.36 | 50.11 | 8137 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-09 16:09:13 | - | 12.32 | 23.13 | 46.59 | 13665 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-09 16:13:14 | - | 14.07 | 24.27 | 33.46 | 20205 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-09 17:12:08 | - | 10.52 | 22.46 | 66.43 | 8719 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-09 17:15:08 | - | 10.93 | 23.00 | 48.64 | 13909 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-09 17:19:08 | - | 13.22 | 28.85 | 39.14 | 18372 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | shombith | 2026-12-10 00:53:09 | 696eb22ae7 | 9.13 | 13.72 | 19.47 | 6693 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameBrittleStarTime | shombith | 2026-12-10 01:21:38 | f981726b85 | 17.50 | 18.24 | 238.97 | 5270 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime | shombith | 2026-12-10 01:24:20 | f981726b85 | 11.92 | 18.17 | 29.35 | 20544 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | belac | 2026-12-10 09:19:40 | e67e759a3c | 9.55 | 15.75 | 36.27 | 13492 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-10 10:03:26 | 68979ae2f8 | 6.49 | 11.64 | 26.16 | 8976 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-10 10:06:27 | 68979ae2f8 | 7.32 | 11.44 | 22.35 | 13771 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-10 10:10:27 | 68979ae2f8 | 7.95 | 12.07 | 21.70 | 15977 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.700895309448242 (+35%) |
| Menu_Main\|S2-1min | belac | 2026-12-10 12:05:42 | a306150a53 | 6.49 | 11.74 | 31.41 | 7880 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-10 12:08:30 | a306150a53 | 14.39 | 60.22 | 34.14 | 13787 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-4min | belac | 2026-12-10 12:08:49 | a306150a53 | 7.72 | 11.71 | 23.56 | 13809 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-10 12:12:43 | a306150a53 | 8.55 | 11.82 | 20.90 | 14383 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 20.899513244628906 (+30%); marker BehaviourUpdate 1.5177 -> 2.2524 ms/frame (+48%); marker UniTaskLoopRunnerPreLateUpdate 0.0007 -> 0.4469 ms/frame (+63743%) |
| Menu_Main\|S2-1min | belac | 2026-12-10 13:54:10 | c09910a755 | 38.00 | 42.79 | 34.18 | 8786 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-10 13:57:06 | c09910a755 | 49.43 | 54.38 | 38.46 | 13225 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | belac | 2026-12-10 13:57:31 | c09910a755 | 49.93 | 55.76 | 55.47 | 13224 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-10 14:01:05 | c09910a755 | 8.27 | 12.25 | 24.38 | 16769 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 24.382339477539062 (+52%); marker BehaviourUpdate 1.5177 -> 2.2849 ms/frame (+51%); marker CoroutinesDelayedCalls 0.0084 -> 0.2126 ms/frame (+2431%) |
| Menu_Main\|S2-1min | belac | 2026-12-10 14:11:06 | c09910a755 | 6.78 | 11.73 | 29.08 | 7471 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-10 14:14:06 | c09910a755 | 7.46 | 11.71 | 25.26 | 9434 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-10 14:18:06 | c09910a755 | 7.22 | 11.65 | 25.60 | 11030 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 25.602869033813477 (+60%); marker BehaviourUpdate 1.5177 -> 2.12 ms/frame (+40%) |
| Menu_Main\|S2-1min | belac | 2026-12-10 14:24:34 | c09910a755 | 7.00 | 11.66 | 26.96 | 7862 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-10 23:10:36 | 5243667c66 | 61.40 | 68.57 | 255.07 | 7916 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | owner | 2026-12-10 23:18:48 | 5243667c66 | 47.21 | 197.88 | 398.22 | 77498 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameSlingshot | yskha | 2026-12-10 23:22:57 | 7454ee78e0 | 8.13 | 17.97 | 183.25 | 360 | not adopted as a baseline (frame cap active) |
| MinigameCorona\|MinigameCorona | owner | 2026-12-10 23:52:07 | 5243667c66 | 20.49 | 63.38 | 195.16 | 8516 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameCorona-slow | owner | 2026-12-10 23:53:51 | 5243667c66 | 343.80 | 1652.75 | 3679.73 | 5307 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-10 23:54:42 | 5243667c66 | 100.07 | 123.02 | 73.49 | 7399 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSkimRace\|SkimRace | owner | 2026-12-11 00:08:32 | 5243667c66 | 9.21 | 29.19 | 192.44 | 625 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|MinigameSkimRace-slow | owner | 2026-12-11 00:12:10 | 5243667c66 | 15.15 | 23.39 | 74.79 | 690 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-11 00:15:35 | 5243667c66 | 92.86 | 116.87 | 70.46 | 6410 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-11 15:37:02 | ce530747aa | 28.59 | 60.22 | 69.11 | 9462 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-11 15:44:37 | ce530747aa | 13.77 | 20.99 | 26.87 | 25401 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 9.977770805358887 -> 13.76542854309082 (+38%); p95Ms 14.783503532409668 -> 20.992502212524414 (+42%); gcKB 16.043190002441406 -> 26.874094009399414 (+68%); marker PlayerLoop 9.9664 -> 13.7615 ms/frame (+38%); marker BehaviourUpdate 1.5177 -> 4.1718 ms/frame (+175%); marker Inl_UniversalRenderTotal 1.6261 -> 2.7807 ms/frame (+71%); marker UniTaskLoopRunnerPreLateUpdate 0.0007 -> 0.5034 ms/frame (+71814%); marker CoroutinesDelayedCalls 0.0084 -> 0.3791 ms/frame (+4413%); marker LightFauna.Feed 0.0085 -> 0.3072 ms/frame (+3514%) |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-11 18:36:59 | - | 52.37 | 60.30 | 63.79 | 8372 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slower-debug | gradi | 2026-12-11 19:09:04 | - | 104.90 | 122.97 | 38.60 | 25475 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-11 22:34:43 | - | 41.20 | 50.87 | 35.95 | 8160 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-11 22:35:27 | - | 53.39 | 108.77 | 35.71 | 9577 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-11 22:37:43 | - | 58.43 | 112.45 | 38.40 | 12984 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-11 22:41:43 | - | 66.26 | 81.65 | 35.58 | 17815 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameRedline\|MinigameRedline-slow | yskha | 2026-12-12 05:03:02 | ce530747aa | 250.70 | 292.42 | 221.13 | 32369 | not adopted as a baseline (frame cap active) |
| MinigameBreakwater\|MinigameBreakwater | yskha | 2026-12-12 05:05:27 | ce530747aa | 8.63 | 18.05 | 69.13 | 9235 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|S2-1min | yskha | 2026-12-12 06:26:37 | 332f962ace | 14.73 | 55.98 | 239.66 | 2223 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | yskha | 2026-12-12 22:42:33 | b5ac34888b | 17.95 | 29.12 | 25.68 | 15113 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 13.767739295959473 -> 17.953746795654297 (+30%); marker PlayerLoop 13.7399 -> 17.9329 ms/frame (+31%); marker BehaviourUpdate 2.5217 -> 5.5733 ms/frame (+121%); marker LateBehaviourUpdate 2.9047 -> 4.1154 ms/frame (+42%); marker UGUI.Rendering.UpdateBatches 0.8188 -> 1.8004 ms/frame (+120%); marker CoroutinesDelayedCalls 0.2016 -> 0.6312 ms/frame (+213%); marker LightFauna.Tick.PrismScan 0.1389 -> 0.5159 ms/frame (+271%); marker LightFauna.Feed 0.0227 -> 0.4377 ms/frame (+1828%) |
| MinigameSlingshot\|Menu_Main-slow | yskha | 2026-12-12 22:47:39 | b5ac34888b | 133.44 | 219.12 | 701.93 | 155 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|Menu_Main-slow | yskha | 2026-12-12 23:33:44 | b5ac34888b | 22.63 | 88.12 | 208.04 | 378 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSlingshot\|MinigameSlingshot | yskha | 2026-12-12 23:35:23 | b5ac34888b | 10.96 | 28.24 | 115.74 | 553 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot | yskha | 2026-12-13 01:39:41 | 67526790a6 | 26.89 | 32.24 | 21.85 | 3610 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | yskha | 2026-12-13 01:42:44 | - | 62.48 | 71.56 | 52.51 | 7617 | not adopted as a baseline (frame cap active, Game view unfocused) |

**Amoebius marker run (allocations are the gate; milliseconds are watched):**

- `SkimRace|I2|3p`: REGRESSION - SkimRace.Pilot.Update allocates 0.004 -> 0.086 KB/frame (+2050%); SkimRace.Pilot.Decide allocates 0.002 -> 0.053 KB/frame (+2550%); PoolRefill.Squirrel Prism allocates 8.908 -> 23.751 KB/frame (+167%); new allocating marker Vessel.Prism.CreateBlock: 4.351 KB/frame; SkimmerImpactor.AcceptImpactee allocates 0.069 -> 0.141 KB/frame (+104%); SkimRace.Driver.GuardMass allocates 0.002 -> 0.053 KB/frame (+2550%); VesselImpactor.AcceptImpactee allocates 3.412 -> 4.05 KB/frame (+19%); PoolActivate.Squirrel Prism allocates 0.726 -> 1.889 KB/frame (+160%); new allocating marker Fauna.Light.Update: 0.515 KB/frame; LightFauna.Feed allocates 0 -> 0.513 KB/frame (n/a); new allocating marker Prism.Destroy.EffectRequest: 0.265 KB/frame; Prism.Create.SpatialBind allocates 0.159 -> 0.276 KB/frame (+74%); PoolRefill.FastGrowPrism allocates 0.693 -> 0.848 KB/frame (+22%); LOD.Sweep allocates 0.493 -> 0.778 KB/frame (+58%); new allocating marker CrystalChargeArcs.Schedule: 0.051 KB/frame; Prism.Create.SOAPRaise allocates 0.278 -> 0.703 KB/frame (+153%); new allocating marker UIThemeLive.Sweep: 0.31 KB/frame; new allocating marker UIThemeLive.Sweep.Collect: 0.31 KB/frame; new allocating marker Prism.CreationQueue.Drain: 0.138 KB/frame; new allocating marker CrystalChargeArcs.Sleep: 0.05 KB/frame
  - top game allocators (KB/frame): `PoolRefill.Squirrel Prism` 23.75, `Vessel.Prism.CreateBlock` 4.35, `VesselImpactor.AcceptImpactee` 4.05, `PoolActivate.Squirrel Prism` 1.89, `PoolRefill.FastGrowPrism` 0.85, `LOD.Sweep` 0.78
  - engine shim, not the game (`Docs/perf/amoebius_known.json`): CrystalDepthPrisms.LateUpdate 3.00 KB/frame - MaterialPropertyBlock.SetVectorArray(Vector4[]) clones the array on every call in Amoebius
  - engine shim, not the game (`Docs/perf/amoebius_known.json`): CrystalChargeArcs.LateUpdate 0.05 KB/frame - Mesh.SetVertices(List)/SetUVs(List<Vector4>)/SetTriangles(List) copy their lists into fres

<!-- perf_hunt:end -->
