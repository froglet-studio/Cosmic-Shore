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

_Last sweep: 2027-01-02T12:45:56Z (`python3 Tools/Build/perf_hunt.py sweep`). Baselines: `Docs/perf/baselines.json` (editor captures), `Docs/perf/amoebius_baselines.json` (Amoebius markers)._

**Static gates:** all OK

| Gate | Result |
|---|---|
| mathf params alloc | OK - mathf-params-alloc check: OK (3549 files) |
| burst MathF (swarm pose) | OK - burst pose gate: OK |
| burst MathF (substrate) | OK - burst substrate gate: OK |
| console logging | OK - console-logging check: 0 PROBLEM(S) (3513 files) |
| per-frame allocation scan | OK - 59 finding(s) (update 1, yield-new-in-loop 46, yield-null loops 12) - was 78 |

**Editor captures sent to Claude from the editor:** 157 on 815 branch(es)

| Scene / label | By | When | Commit | CPU busy ms | p95 ms | GC KB/f | Prisms | Verdict |
|---|---|---|---|---:|---:|---:|---:|---|
| MinigameSkimRace\|S_SkimRace_I2 | yskha | 2026-10-08 06:35:23 | - | 13.12 | 19.87 | 30.22 | 9568 | invalid: not compared - ERROR  0.32 ms/frame of Burst jobs ran as MANAGED code (ShellContactQueryJob 0.23 ms, PrismRender.TransformFlush 0.06 ms, LOD.Sweep 0.03 ms) - the Burst fix is not in effect; read the 'burst' section |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-16 14:51:10 | - | 6.48 | 19.19 | 84.01 | 10830 | within baseline (WARN contaminated: frame cap active, Third Eye / extra camera) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-16 15:42:28 | - | 6.01 | 18.97 | 96.07 | 12793 | REGRESSION (WARN contaminated: frame cap active): marker LateBehaviourUpdate 0.3973 -> 0.6018 ms/frame (+51%) |
| Menu_Main\|Garland | mrglo | 2026-10-16 16:35:36 | - | 3.85 | 18.77 | 117.82 | 16882 | within baseline (WARN contaminated: frame cap active, Game view unfocused) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-17 06:15:18 | - | 7.38 | 19.17 | 92.31 | 11442 | within baseline (WARN contaminated: frame cap active, Third Eye / extra camera) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-17 06:25:43 | - | 5.92 | 18.69 | 107.79 | 11966 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): gcKB 84.00566864013672 -> 107.78675079345703 (+28%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-17 07:09:38 | - | 6.05 | 19.34 | 93.89 | 12409 | within baseline (WARN contaminated: frame cap active, Third Eye / extra camera) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-10-25 15:19:30 | - | 8.76 | 23.27 | 88.84 | 12344 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera, Game view unfocused): cpuBusyMs 6.47861385345459 -> 8.757814407348633 (+35%); p95Ms 19.186302185058594 -> 23.271499633789062 (+21%); marker LateBehaviourUpdate 0.3973 -> 2.44 ms/frame (+514%) |
| Menu_Main\|S2-4min | will | 2026-10-28 11:13:55 | - | 6.63 | 10.25 | 42.38 | 9301 | invalid: not compared - ERROR  0.77 ms/frame of Burst jobs ran as MANAGED code (UpdateOldEntitiesGraphicsChunksJob 0.30 ms, EmitDrawCommandsJob 0.13 ms, DrawBinSort:MergeSlicesJob 0.08 ms, ShellContactQueryJob 0.04 ms) - the Burst fix is not in effect; read the 'burst' section; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|menu-main | yskha-phone | 2026-11-02 11:59:39 | unknown | 11.64 | 25.03 | 13.87 | 6797 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | will | 2026-11-08 21:11:11 | 2cf1b6587f | 3.79 | 5.38 | 17.38 | 7742 | within baseline |
| Menu_Main\|S2-4min | will | 2026-11-08 21:21:01 | b4600128cd | 3.87 | 5.02 | 16.20 | 4424 | within baseline (WARN contaminated: Game view unfocused) |
| Menu_Main\|S2-4min | will | 2026-11-08 21:30:35 | b4600128cd | 3.64 | 5.01 | 17.37 | 11975 | within baseline (WARN contaminated: Game view unfocused) |
| Menu_Main\|S2-4min | will | 2026-11-09 12:18:51 | d07176ee34 | 3.80 | 6.65 | 17.91 | 12339 | REGRESSION: p95Ms 5.383793830871582 -> 6.65119743347168 (+24%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-23 13:46:40 | - | 3.26 | 17.55 | 160.95 | 11522 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 160.951171875 (+92%) |
| MinigameDogFight\|MinigameDogFight | will | 2026-11-23 21:20:05 | aa2a38200f | 3.23 | 7.24 | 20.22 | 11441 | within baseline |
| Menu_Main\|MinigamePerchRun | will | 2026-11-23 21:53:24 | 3b9cbf31ae | 5.97 | 7.70 | 103.13 | 4393 | not adopted as a baseline (Third Eye / extra camera) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-25 09:43:20 | c6d0470c02 | 4.37 | 18.90 | 136.41 | 11411 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 136.4090576171875 (+62%); marker BehaviourUpdate 1.2185 -> 1.9142 ms/frame (+57%); marker LateBehaviourUpdate 0.3973 -> 0.7113 ms/frame (+79%); marker CoroutinesDelayedCalls 0.1813 -> 0.4711 ms/frame (+160%); marker LightFauna.Tick.PrismScan 0.13 -> 0.3302 ms/frame (+154%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-26 07:20:22 | c6d0470c02 | 4.67 | 17.29 | 168.12 | 11256 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 168.12294006347656 (+100%); marker BehaviourUpdate 1.2185 -> 1.6914 ms/frame (+39%); marker CoroutinesDelayedCalls 0.1813 -> 0.5305 ms/frame (+193%); marker LightFauna.Tick.PrismScan 0.13 -> 0.4052 ms/frame (+212%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-26 07:35:31 | 0b161b0e22 | 4.01 | 17.16 | 181.32 | 10697 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 181.32281494140625 (+116%) |
| Voyage\|Voyage | ashle | 2026-12-01 12:12:02 | f01b4acd7f | 13.96 | 21.10 | 40.11 | 31406 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | ashle | 2026-12-01 12:32:07 | f01b4acd7f | 8.51 | 21.05 | 177.44 | 410 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | ashle | 2026-12-03 16:00:49 | cc9d654828 | 18.31 | 24.70 | 28.94 | 13297 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|MinigameScarabScramble | ashle | 2026-12-04 14:59:55 | cc9d654828 | 23.97 | 29.16 | 339.19 | 4746 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-08 01:16:17 | e84f008646 | 29.33 | 55.40 | 125.01 | 50621 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-08 01:22:06 | e84f008646 | 46.33 | 74.75 | 178.99 | 82227 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-08 03:13:45 | 0f4dbb3775 | 30.72 | 52.36 | 79.24 | 46287 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-08 03:14:59 | 0f4dbb3775 | 56.83 | 120.11 | 157.43 | 65894 | not adopted as a baseline (frame cap active) |
| MinigameKelpwood\|MinigameKelpwood | shombith | 2026-12-09 01:37:52 | 7bf311c346 | 10.20 | 16.55 | 24.28 | 3442 | not adopted as a baseline (frame cap active) |
| MinigameTapestry\|MinigameTapestry | shombith | 2026-12-09 01:44:14 | 7bf311c346 | 7.93 | 12.36 | 19.58 | 1501 | not adopted as a baseline (frame cap active) |
| MinigameGlasshouse\|MinigameGlasshouse | shombith | 2026-12-09 01:46:55 | 7bf311c346 | 11.07 | 16.37 | 24.20 | 3875 | not adopted as a baseline (frame cap active) |
| MinigameFlitstrike\|MinigameFlitstrike | shombith | 2026-12-09 01:53:34 | 7bf311c346 | 13.09 | 20.61 | 142.38 | 11053 | not adopted as a baseline (frame cap active) |
| MinigameShockfront\|MinigameShockfront | shombith | 2026-12-09 01:58:05 | 7bf311c346 | 17.39 | 26.08 | 23.10 | 19970 | not adopted as a baseline (frame cap active) |
| MinigamePodHunt\|MinigamePodHunt | shombith | 2026-12-09 02:03:25 | 7bf311c346 | 18.95 | 26.35 | 33.48 | 18354 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameUndertow\|MinigameUndertow | shombith | 2026-12-09 02:05:55 | 7bf311c346 | 20.89 | 30.18 | 48.70 | 18851 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-10 00:53:09 | 696eb22ae7 | 9.13 | 13.72 | 19.47 | 6693 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-10 01:09:19 | f981726b85 | 10.85 | 16.24 | 20.63 | 5399 | not adopted as a baseline (frame cap active) |
| MinigameScurryMultiplayer_Gameplay\|MinigameScurryMultiplayer_Gameplay | shombith | 2026-12-10 01:14:33 | f981726b85 | 16.52 | 32.41 | 31.59 | 76645 | not adopted as a baseline (frame cap active) |
| MinigameRedline\|MinigameRedline | shombith | 2026-12-10 01:18:13 | f981726b85 | 21.80 | 38.36 | 95.53 | 28603 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameBrittleStarTime | shombith | 2026-12-10 01:21:38 | f981726b85 | 17.50 | 18.24 | 238.97 | 5270 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime | shombith | 2026-12-10 01:24:20 | f981726b85 | 11.92 | 18.17 | 29.35 | 20544 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | owner | 2026-12-10 23:18:48 | 5243667c66 | 47.21 | 197.88 | 398.22 | 77498 | not adopted as a baseline (frame cap active) |
| MinigameCorona\|MinigameCorona | owner | 2026-12-10 23:52:07 | 5243667c66 | 20.49 | 63.38 | 195.16 | 8516 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameCorona-slow | owner | 2026-12-10 23:53:51 | 5243667c66 | 343.80 | 1652.75 | 3679.73 | 5307 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | owner | 2026-12-11 00:08:32 | 5243667c66 | 9.21 | 29.19 | 192.44 | 625 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|MinigameSkimRace-slow | owner | 2026-12-11 00:12:10 | 5243667c66 | 15.15 | 23.39 | 74.79 | 690 | not adopted as a baseline (frame cap active) |
| MinigameTrawl\|MinigameTrawl | owner | 2026-12-14 00:05:33 | 33c6cc595c | 12.66 | 26.45 | 33.90 | 7102 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | owner | 2026-12-15 23:10:45 | 4a1f39c8ae | 73.01 | 163.84 | 51.45 | 20258 | invalid: not compared - ERROR  on battery, and the main thread waited 37 ms a frame (35% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameLandslide\|MinigameLandslide-slow | owner | 2026-12-15 23:35:50 | 4a1f39c8ae | 64.04 | 243.69 | 135.91 | 17910 | invalid: not compared - ERROR  on battery, and the main thread waited 66 ms a frame (43% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|Garland | owner | 2026-12-15 23:48:56 | 4a1f39c8ae | 16.96 | 26.11 | 32.00 | 29002 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): cpuBusyMs 10.338772773742676 -> 16.96377182006836 (+64%); marker PlayerLoop 12.32 -> 16.9441 ms/frame (+38%); marker Inl_UniversalRenderTotal 2.0078 -> 3.3304 ms/frame (+66%); marker BehaviourUpdate 1.7693 -> 3.0452 ms/frame (+72%); marker CoroutinesDelayedCalls 0.1594 -> 0.4127 ms/frame (+159%) |
| MinigamePerchRun\|MinigamePerchRun | shombith | 2026-12-16 03:40:06 | f206a81909 | 2.33 | 7.49 | 63.81 | 0 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|S2-1min | shombith | 2026-12-16 22:26:09 | 1988fd599f | 24.86 | 28.48 | 115.40 | 153 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Menu_Main-slower-debug | gradi | 2026-12-18 03:19:09 | - | 152.21 | 316.28 | 158.87 | 11805 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slower-debug | gradi | 2026-12-18 03:43:02 | - | 122.39 | 211.90 | 148.50 | 14043 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-12-18 10:25:02 | eb8892fb78 | 6.52 | 11.69 | 32.50 | 8721 | not adopted as a baseline (frame cap active) |
| MinigameBroodRush\|MinigameBroodRush-debug | gradi | 2026-12-18 20:57:47 | - | 10.93 | 22.10 | 44.96 | 807 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Garland | yskha | 2026-12-19 00:27:13 | 608d4c83f4 | 13.86 | 20.38 | 47.82 | 12043 | REGRESSION (WARN contaminated: frame cap active): gcKB 31.3652400970459 -> 47.818382263183594 (+52%); marker UGUI.Rendering.UpdateBatches 0.8188 -> 2.1218 ms/frame (+159%) |
| Voyage\|S2-1min-debug | gradi | 2026-12-19 02:15:24 | - | 27.78 | 68.59 | 309.37 | 4089 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | owner | 2026-12-19 21:41:33 | cffe50cdfb | 364.85 | 400.68 | 134.66 | 7101 | invalid: not compared - ERROR  on battery, and the main thread waited 211 ms a frame (59% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Voyage\|Voyage | owner | 2026-12-19 21:43:23 | cffe50cdfb | 9.21 | 30.67 | 60.10 | 441 | not adopted as a baseline (frame cap active) |
| MinigameWindrow\|MinigameWindrow | owner | 2026-12-19 22:09:22 | cffe50cdfb | 20.60 | 30.28 | 180.72 | 25399 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameMarionette | owner | 2026-12-19 22:11:26 | cffe50cdfb | 30.89 | 49.47 | 141.75 | 2007 | not adopted as a baseline (frame cap active) |
| MinigameSpearline\|MinigameSpearline-slow | owner | 2026-12-19 22:19:53 | cffe50cdfb | 25.13 | 53.50 | 37.61 | 1493 | not adopted as a baseline (frame cap active) |
| MinigameSpearline\|MinigameSpearline | owner | 2026-12-19 22:20:56 | cffe50cdfb | 19.33 | 22.59 | 21.74 | 2348 | not adopted as a baseline (frame cap active) |
| MinigameSpearline\|MinigameSpearline | owner | 2026-12-19 22:34:49 | cffe50cdfb | 17.74 | 23.98 | 26.84 | 2659 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | owner | 2026-12-19 23:03:06 | cffe50cdfb | 15.48 | 27.78 | 32.19 | 27378 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot-build | yskha | 2026-12-20 13:41:31 | unknown | 2.27 | 16.67 | 675.68 | 0 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|Voyage-slow-debug | gradi | 2026-12-21 02:28:24 | - | 282.99 | 360.17 | 5569.47 | 5037 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Voyage-slow-debug | gradi | 2026-12-21 04:30:53 | - | 318.30 | 626.44 | 5813.75 | 4986 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slower-debug | gradi | 2026-12-21 04:34:07 | - | 190.40 | 219.56 | 2708.67 | 11186 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|S2-4min-debug | gradi | 2026-12-21 13:16:45 | - | 15.58 | 23.59 | 110.73 | 299 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot-debug | gradi | 2026-12-21 13:18:30 | - | 13.19 | 23.95 | 28.83 | 2489 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Maelstrom\|Maelstrom-slow | owner | 2026-12-22 00:19:33 | 064af1c440 | 112.01 | 123.15 | 76.80 | 24617 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameJoust_Gameplay\|MinigameJoust_Gameplay | owner | 2026-12-22 00:21:39 | 064af1c440 | 20.83 | 24.69 | 38.97 | 27773 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-12-22 00:36:09 | 064af1c440 | 65.70 | 70.46 | 37.64 | 12782 | not adopted as a baseline (frame cap active) |
| MinigameRiposte\|MinigameRiposte-slow | owner | 2026-12-22 00:37:17 | 064af1c440 | 39.87 | 67.56 | 40.17 | 1327 | not adopted as a baseline (frame cap active) |
| MinigameFlatline\|MinigameFlatline | owner | 2026-12-22 00:48:41 | 064af1c440 | 62.51 | 66.19 | 31.53 | 2992 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-12-22 00:53:22 | 064af1c440 | 56.63 | 62.69 | 43.22 | 10923 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot-debug | yskha | 2026-12-22 23:38:41 | - | 7.17 | 18.30 | 41.69 | 769 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameRailrush\|MinigameRailrush-build | yskha | 2026-12-23 05:33:06 | unknown | 23.85 | 34.90 | 1247.77 | 3995 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameRailrush\|MinigameRailrush-build | yskha | 2026-12-23 05:40:25 | unknown | 19.71 | 29.08 | 1148.40 | 4102 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameDenBuilder\|Menu_Main-slow | owner | 2026-12-24 01:16:55 | ecdebd9406 | 80.26 | 86.26 | 273.93 | 773 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| MinigameDenBuilder\|MinigameDenBuilder-slow | owner | 2026-12-24 01:17:34 | ecdebd9406 | 67.04 | 71.30 | 100.18 | 875 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSkimRace\|SkimRace-debug | yskha | 2026-12-24 03:04:39 | - | 13.72 | 19.48 | 21.74 | 1029 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-debug | gradi | 2026-12-24 11:02:16 | - | 13.84 | 24.01 | 46.19 | 10395 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slow-debug | gradi | 2026-12-24 11:06:08 | - | 136.57 | 241.99 | 403.86 | 35992 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-debug | gradi | 2026-12-24 11:19:43 | - | 14.49 | 26.10 | 107.06 | 12733 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slow-debug | gradi | 2026-12-24 11:23:36 | - | 115.93 | 248.72 | 352.09 | 43939 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slower-debug | gradi | 2026-12-24 11:28:42 | - | 199.74 | 531.87 | 423.94 | 75661 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | yskha | 2026-12-24 15:13:23 | 74a95519e8 | 22.14 | 27.33 | 25.09 | 17520 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): cpuBusyMs 11.583251953125 -> 22.135778427124023 (+91%); p95Ms 15.22900390625 -> 27.331300735473633 (+79%); marker PlayerLoop 11.5601 -> 22.0651 ms/frame (+91%); marker UGUI.Rendering.UpdateBatches 4.1482 -> 9.6468 ms/frame (+133%); marker Inl_UniversalRenderTotal 1.5724 -> 3.7584 ms/frame (+139%); marker CoroutinesDelayedCalls 0.0957 -> 0.3283 ms/frame (+243%) |
| MinigameSkimRace\|SkimRace | yskha | 2026-12-24 15:16:29 | 74a95519e8 | 14.62 | 19.09 | 31.73 | 2131 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | yskha | 2026-12-24 16:35:42 | 2d2a9c5796 | 11.28 | 18.31 | 33.51 | 20366 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): marker UGUI.Rendering.UpdateBatches 0.8188 -> 1.9005 ms/frame (+132%) |
| MinigameSkimRace\|SkimRace | yskha | 2026-12-24 16:43:38 | 2d2a9c5796 | 7.41 | 17.68 | 75.10 | 4378 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|S2-1min | bidipta | 2026-12-27 18:46:36 | 4043830c9d | 45.92 | 74.16 | 265.32 | 1962 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|MinigameSkimRace-slow | bidipta | 2026-12-27 18:50:36 | 4043830c9d | 12.89 | 66.92 | 81.78 | 3593 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | eaashita | 2026-12-28 04:06:42 | 027b047861 | 7.71 | 10.76 | 24.56 | 13148 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | eaashita | 2026-12-28 04:10:42 | 027b047861 | 8.49 | 11.85 | 28.21 | 19640 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|Menu_Main-slow-debug | gradi | 2026-12-28 12:25:30 | - | 19.07 | 18.80 | 223.47 | 2436 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|SkimRace-debug | gradi | 2026-12-28 15:36:42 | - | 13.24 | 36.36 | 72.42 | 8556 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|MinigameSkimRace-slow-debug | gradi | 2026-12-28 15:50:59 | - | 19.08 | 44.46 | 34.74 | 27535 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|MinigameScarabScramble-debug | gradi | 2026-12-28 16:40:55 | - | 17.70 | 19.85 | 293.26 | 4854 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-28 16:50:24 | - | 72.38 | 130.50 | 3390.95 | 12921 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-28 16:54:49 | - | 73.50 | 95.13 | 230.37 | 11774 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | eaashita | 2026-12-29 01:08:33 | 8650edb6721 | 7.17 | 11.64 | 37.68 | 8614 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | eaashita | 2026-12-29 01:11:02 | 8650edb6721 | 6.08 | 11.99 | 37.38 | 7031 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | eaashita | 2026-12-29 02:28:30 | 7ebae61754b | 10.52 | 14.21 | 28.86 | 20652 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | eaashita | 2026-12-29 02:32:33 | 7ebae61754b | 13.05 | 17.70 | 212.68 | 548 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|Menu_Main-slower | belac | 2026-12-29 10:11:27 | 8c817a6c976 | 321.23 | 9566.56 | 71160.43 | 150920 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | belac | 2026-12-29 10:12:47 | 8c817a6c976 | 12.42 | 18.02 | 38.18 | 21266 | not adopted as a baseline (frame cap active) |
| MinigameBloomrush\|MinigameBloomrush-slow | zac | 2026-12-29 21:49:05 | 7ebae61754b | 32.77 | 77.16 | 287.19 | 7549 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | zac | 2026-12-29 21:53:05 | 7ebae61754b | 19.13 | 72.17 | 109.18 | 6573 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-29 23:30:31 | - | 20.93 | 27.17 | 33.65 | 8469 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-29 23:33:31 | - | 11.22 | 15.32 | 19.96 | 13172 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-29 23:37:31 | - | 11.67 | 17.06 | 19.73 | 19121 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|SkimRace | bidipta | 2026-12-29 23:54:25 | 37d8de1ea23 | 7.72 | 22.02 | 108.59 | 4739 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | bidipta | 2026-12-30 00:08:41 | 37d8de1ea23 | 43.23 | 96.22 | 257.18 | 13556 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | bidipta | 2026-12-30 03:24:13 | 32baf82fd9c | 21.10 | 33.20 | 177.95 | 12976 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | bidipta | 2026-12-30 04:39:44 | 480feac366b | 18.56 | 26.51 | 173.71 | 16314 | not adopted as a baseline (frame cap active) |
| MinigameScarabRally\|S2-1min-debug | yskha | 2026-12-30 05:14:14 | - | 25.57 | 43.32 | 174.84 | 160 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot-debug | yskha | 2026-12-30 05:22:38 | - | 12.23 | 18.44 | 61.49 | 670 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|SkimRace-debug | yskha | 2026-12-30 06:07:39 | - | 20.27 | 34.90 | 174.12 | 20376 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|MinigameSkimRace-slow-debug | yskha | 2026-12-30 06:10:44 | - | 63.14 | 96.52 | 100.54 | 18377 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-30 14:22:36 | - | 9.57 | 13.18 | 23.15 | 7801 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-30 14:25:36 | - | 9.85 | 13.77 | 20.00 | 13318 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-30 14:29:36 | - | 9.18 | 13.09 | 18.16 | 18254 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBroadside\|MinigameBroadside | zac | 2026-12-30 19:46:01 | 7ebae61754b | 11.98 | 18.87 | 28.76 | 17984 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | zac | 2026-12-30 20:47:54 | 7ebae61754b | 31.27 | 53.21 | 50.51 | 6909 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | zac | 2026-12-30 20:51:23 | 7ebae61754b | 12.27 | 17.19 | 21.61 | 13380 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameScarabRally\|Menu_Main-slow-debug | yskha | 2026-12-30 23:51:27 | - | 48.26 | 95.88 | 532.75 | 189 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | zac | 2026-12-31 03:39:48 | 6a25f434d7c | 20.57 | 30.73 | 28.01 | 8624 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | bidipta | 2026-12-31 07:14:45 | 45b8aa2fd09 | 20.81 | 32.61 | 168.66 | 8512 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|MinigameScarabRally | bidipta | 2026-12-31 07:16:30 | - | 49.56 | 53.32 | 1011.05 | 4705 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|SkimRace | belac | 2026-12-31 09:33:49 | 94c4a6ab22b | 9.45 | 17.58 | 27.85 | 11423 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameSkimRace-slow | belac | 2026-12-31 09:43:53 | 94c4a6ab22b | 22.61 | 16.79 | 291.46 | 4861 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-31 09:57:50 | 874b2ce7dc8 | 8.29 | 11.81 | 20.45 | 8496 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-31 10:00:50 | 874b2ce7dc8 | 8.78 | 11.97 | 19.21 | 13560 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | belac | 2026-12-31 10:04:52 | 874b2ce7dc8 | 9.66 | 14.77 | 21.13 | 20673 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 21.128442764282227 (+32%); marker BehaviourUpdate 1.5177 -> 2.4791 ms/frame (+63%) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-31 10:09:23 | 874b2ce7dc8 | 66.23 | 104.90 | 124.91 | 8260 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-31 12:42:15 | 21a855cac93 | 8.55 | 12.55 | 23.73 | 8512 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-31 12:45:18 | 21a855cac93 | 20.96 | 26.28 | 33.04 | 16511 | not adopted as a baseline (frame cap active) |
| MinigameScarabRally\|MinigameScarabRally | belac | 2026-12-31 12:48:11 | 21a855cac93 | 6.30 | 11.47 | 31.84 | 5126 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | zac | 2026-12-31 13:36:52 | 94c4a6ab22b | 18.71 | 52.37 | 29.12 | 8100 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | bidipta | 2026-12-31 23:38:58 | 874b2ce7dc8 | 38.25 | 79.31 | 299.28 | 27684 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | bidipta | 2027-01-01 00:09:33 | 874b2ce7dc8 | 12.61 | 25.49 | 23.96 | 13439 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | bidipta | 2027-01-01 00:13:35 | 874b2ce7dc8 | 27.45 | 34.82 | 22.91 | 17387 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameScarabRally | bidipta | 2027-01-01 01:00:49 | 874b2ce7dc8 | 13.96 | 25.71 | 302.07 | 2627 | not adopted as a baseline (frame cap active) |
| MinigameScarabRally\|MinigameScarabRally | bidipta | 2027-01-01 01:27:47 | d1c223b3deb | 10.49 | 24.43 | 39.79 | 6580 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameScarabRally\|MinigameScarabRally-debug | yskha | 2027-01-01 02:03:11 | - | 11.15 | 17.62 | 27.78 | 5680 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | yskha | 2027-01-01 02:11:07 | - | 15.38 | 23.99 | 40.90 | 8123 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | yskha | 2027-01-01 02:14:07 | - | 13.92 | 20.26 | 22.02 | 11364 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameScarabRally\|MinigameScarabRally-debug | yskha | 2027-01-01 02:18:11 | - | 11.34 | 16.55 | 30.65 | 5485 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | yskha | 2027-01-01 02:31:01 | - | 15.42 | 21.47 | 24.09 | 17454 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameScarabScramble\|MinigameScarabScramble-debug | yskha | 2027-01-01 03:00:38 | - | 10.69 | 18.13 | 26.68 | 10981 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSerpentHood\|MinigameSerpentHood-debug | yskha | 2027-01-01 03:09:14 | - | 15.12 | 21.40 | 22.19 | 14814 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSerpentHood\|MinigameSerpentHood | bidipta | 2027-01-01 03:09:20 | 21a855cac93 | 11.44 | 24.42 | 29.80 | 14939 | not adopted as a baseline (frame cap active) |
| Maelstrom\|Maelstrom-debug | yskha | 2027-01-01 03:14:01 | - | 13.05 | 18.00 | 20.12 | 10884 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Maelstrom\|Maelstrom | bidipta | 2027-01-01 03:14:09 | 21a855cac93 | 15.94 | 21.18 | 32.11 | 10908 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |

**Amoebius marker run (allocations are the gate; milliseconds are watched):**

- `SkimRace|I2|3p`: REGRESSION - SkimRace.Pilot.Update allocates 0.004 -> 0.139 KB/frame (+3375%); SkimRace.Pilot.Decide allocates 0.002 -> 0.085 KB/frame (+4150%); new allocating marker FloraGrowthPump.LateUpdate: 55.194 KB/frame; new allocating marker ThemeManager.Update: 10.302 KB/frame; new allocating marker SpindleLod.Tick: 0.451 KB/frame; SkimRace.Pilot.FillObstacles allocates 0.002 -> 0.053 KB/frame (+2550%); PoolRefill.Squirrel Prism allocates 8.908 -> 29.819 KB/frame (+235%); SkimRace.Driver.GuardMass allocates 0.002 -> 0.085 KB/frame (+4150%); new allocating marker Fauna.Boid.Update: 2.367 KB/frame; VesselImpactor.AcceptImpactee allocates 3.412 -> 4.971 KB/frame (+46%); new allocating marker Vessel.Prism.CreateBlock: 6.513 KB/frame; new allocating marker Prism.Destroy.EffectRequest: 0.862 KB/frame; Prism.Create.SpatialBind allocates 0.159 -> 3.662 KB/frame (+2203%); new allocating marker CrystalRaceRing.LateUpdate: 4.672 KB/frame; SkimmerImpactor.AcceptImpactee allocates 0.069 -> 0.26 KB/frame (+277%); Fauna.BodySync allocates 0.002 -> 0.268 KB/frame (+13300%); new allocating marker PoolMiss.Squirrel Prism: 1.343 KB/frame; Cell.VolumeSum allocates 0 -> 0.32 KB/frame (n/a); DomainVolumeIndicator.Sample allocates 0 -> 0.32 KB/frame (n/a); PoolActivate.Squirrel Prism allocates 0.726 -> 2.164 KB/frame (+198%); PoolRefill.FastGrowPrism allocates 0.693 -> 0.939 KB/frame (+35%); new allocating marker Fauna.Light.Update: 0.132 KB/frame; LOD.Sweep allocates 0.493 -> 3.286 KB/frame (+567%); new allocating marker CrystalChargeArcs.Schedule: 0.141 KB/frame; new allocating marker CrystalChargeArcs.Rebuild: 0.721 KB/frame; new allocating marker Prism.Destroy.Setup: 0.128 KB/frame; new allocating marker InputController.Update: 0.133 KB/frame; new allocating marker SpindleLod.Drain: 0.113 KB/frame; Prism.Create.SOAPRaise allocates 0.278 -> 1.679 KB/frame (+504%); TeamCrystalImpactor.AcceptImpactee allocates 0.022 -> 0.084 KB/frame (+282%); ForcefieldCrackleController.Update allocates 0.497 -> 0.581 KB/frame (+17%); new allocating marker Prism.Destroy.StatRaise: 0.123 KB/frame; new allocating marker UIThemeLive.Sweep: 0.207 KB/frame; SnowChanger.RenderMeshInstanced allocates 0 -> 3.049 KB/frame (n/a); new allocating marker UIThemeLive.Sweep.Collect: 0.207 KB/frame; new allocating marker Prism.CreationQueue.Drain: 0.098 KB/frame; Cell.VolumeSum.Snapshot allocates 0 -> 0.32 KB/frame (n/a); new allocating marker CrystalChargeArcs.Rebuild.Upload: 0.685 KB/frame; new allocating marker CrystalChargeArcs.Sleep: 0.138 KB/frame
  - top game allocators (KB/frame): `FloraGrowthPump.LateUpdate` 55.19, `PoolRefill.Squirrel Prism` 29.82, `ThemeManager.Update` 10.30, `Vessel.Prism.CreateBlock` 6.51, `VesselImpactor.AcceptImpactee` 4.97, `CrystalRaceRing.LateUpdate` 4.67
  - engine shim, not the game (`Docs/perf/amoebius_known.json`): CrystalDepthPrisms.LateUpdate 11.86 KB/frame - MaterialPropertyBlock.SetVectorArray(Vector4[]) clones the array on every call in Amoebius
  - engine shim, not the game (`Docs/perf/amoebius_known.json`): CrystalChargeArcs.LateUpdate 0.86 KB/frame - Mesh.SetVertices(List)/SetUVs(List<Vector4>)/SetTriangles(List) copy their lists into fres

<!-- perf_hunt:end -->
