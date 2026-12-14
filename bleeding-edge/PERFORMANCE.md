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

_Last sweep: 2026-12-14T23:26:56Z (`python3 Tools/Build/perf_hunt.py sweep`). Baselines: `Docs/perf/baselines.json` (editor captures), `Docs/perf/amoebius_baselines.json` (Amoebius markers)._

**Static gates:** 1 FAILING

| Gate | Result |
|---|---|
| mathf params alloc | FAIL - mathf-params-alloc check: 1 FAILURE(S) |
| burst MathF (swarm pose) | OK - burst pose gate: OK |
| burst MathF (substrate) | OK - burst substrate gate: OK |
| console logging | OK - console-logging check: 0 PROBLEM(S) (3406 files) |
| per-frame allocation scan | OK - 59 finding(s) (update 1, yield-new-in-loop 46, yield-null loops 12) - was 78 |

**Editor captures sent to Claude from the editor:** 231 on 265 branch(es)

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
| MinigameSerpentTime\|froglet-compute-Serpent_SerpentTime_I3 | shombith | 2026-11-02 01:32:05 | - | 19.05 | 61.46 | 108.38 | 5665 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|menu-main | yskha-phone | 2026-11-02 11:59:39 | unknown | 11.64 | 25.03 | 13.87 | 6797 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | will | 2026-11-08 21:11:11 | 2cf1b6587f | 3.79 | 5.38 | 17.38 | 7742 | within baseline |
| Menu_Main\|S2-4min | will | 2026-11-08 21:21:01 | b4600128cd | 3.87 | 5.02 | 16.20 | 4424 | within baseline (WARN contaminated: Game view unfocused) |
| Menu_Main\|S2-4min | will | 2026-11-08 21:30:35 | b4600128cd | 3.64 | 5.01 | 17.37 | 11975 | within baseline (WARN contaminated: Game view unfocused) |
| Menu_Main\|S2-4min | will | 2026-11-09 12:18:51 | d07176ee34 | 3.80 | 6.65 | 17.91 | 12339 | REGRESSION: p95Ms 5.383793830871582 -> 6.65119743347168 (+24%) |
| Menu_Main\|S2-4min | shombith | 2026-11-15 00:34:03 | 4b1a7f4f00 | 13.04 | 22.38 | 23.78 | 11250 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-16 19:43:35 | b102c3063b | 11.93 | 17.22 | 23.96 | 25120 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-16 19:50:49 | b102c3063b | 8.03 | 9.80 | 18.04 | 22848 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-17 01:55:59 | 846ce38d13 | 14.61 | 21.00 | 29.19 | 26236 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 02:50:34 | 339cdda62c | 18.79 | 29.38 | 31.13 | 36237 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 04:06:02 | 77b1f8b3d9 | 17.80 | 29.95 | 55.75 | 34994 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 04:51:54 | b8ae5f848a | 13.05 | 23.68 | 111.43 | 33765 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 21:28:50 | 38a287f7f1 | 12.75 | 20.47 | 23.60 | 26056 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 21:58:38 | baeb72fb9e | 16.08 | 28.43 | 66.42 | 33240 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 22:02:35 | baeb72fb9e | 15.51 | 22.98 | 31.27 | 26713 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-17 23:56:07 | e958b115c8 | 18.53 | 31.02 | 27.85 | 47208 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-18 00:47:49 | 058d05deb1 | 17.82 | 31.60 | 50.87 | 34679 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-18 01:56:52 | d825919816 | 18.46 | 25.44 | 43.77 | 30519 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-18 02:18:21 | 5ffa35a5b9 | 18.46 | 28.63 | 49.81 | 32946 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-18 02:53:56 | 537d75b39e | 18.59 | 26.00 | 41.16 | 33915 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-11-18 02:59:58 | 537d75b39e | 64.03 | 98.56 | 148.14 | 97362 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-11-21 03:31:04 | 87ba45b9a2 | 10.64 | 16.13 | 33.74 | 6935 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-21 03:33:51 | 87ba45b9a2 | 18.52 | 26.21 | 35.83 | 36140 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main | shombith | 2026-11-21 16:41:35 | 4e4f3eaa65 | 19.99 | 30.55 | 35.38 | 10279 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main | shombith | 2026-11-21 16:48:44 | 4e4f3eaa65 | 13.69 | 19.75 | 29.76 | 9573 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main | shombith | 2026-11-21 17:25:05 | f3fd8a7833 | 20.86 | 110.07 | 33.66 | 10727 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-23 13:46:40 | - | 3.26 | 17.55 | 160.95 | 11522 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 160.951171875 (+92%) |
| MinigameDogFight\|MinigameDogFight | will | 2026-11-23 21:20:05 | aa2a38200f | 3.23 | 7.24 | 20.22 | 11441 | within baseline |
| Menu_Main\|MinigamePerchRun | will | 2026-11-23 21:53:24 | 3b9cbf31ae | 5.97 | 7.70 | 103.13 | 4393 | not adopted as a baseline (Third Eye / extra camera) |
| Menu_Main\|S2-4min | shombith | 2026-11-23 22:37:15 | f4f6930898 | 11.30 | 15.67 | 226.46 | 298 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | shombith | 2026-11-23 22:41:02 | f4f6930898 | 14.72 | 20.89 | 20.97 | 10656 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameRegatta\|MinigameRegatta | shombith | 2026-11-23 22:56:03 | f4f6930898 | 26.94 | 49.28 | 117.21 | 18392 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-23 23:20:47 | f4f6930898 | 12.78 | 17.07 | 21.71 | 14908 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-11-23 23:22:10 | f4f6930898 | 23.50 | 40.81 | 27.24 | 17688 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameRegatta\|MinigameRegatta | shombith | 2026-11-23 23:24:31 | f4f6930898 | 16.93 | 30.71 | 78.43 | 18643 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | shombith | 2026-11-24 17:31:17 | 1eac45dfff | 10.69 | 14.89 | 18.08 | 6097 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | shombith | 2026-11-24 17:35:17 | 1eac45dfff | 10.65 | 15.82 | 18.27 | 6097 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | shombith | 2026-11-25 06:03:43 | 92b8a83323 | 13.17 | 20.46 | 20.27 | 41482 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Ourobor | shombith | 2026-11-25 06:07:43 | 92b8a83323 | 13.01 | 17.24 | 21.50 | 43599 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-25 09:43:20 | c6d0470c02 | 4.37 | 18.90 | 136.41 | 11411 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 136.4090576171875 (+62%); marker BehaviourUpdate 1.2185 -> 1.9142 ms/frame (+57%); marker LateBehaviourUpdate 0.3973 -> 0.7113 ms/frame (+79%); marker CoroutinesDelayedCalls 0.1813 -> 0.4711 ms/frame (+160%); marker LightFauna.Tick.PrismScan 0.13 -> 0.3302 ms/frame (+154%) |
| MinigamePerchRun\|Menu_Main-slow | shombith | 2026-11-26 01:13:25 | 79adc2eacf | 17.22 | 15.77 | 73.33 | 94 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigamePerchRun\|MinigamePerchRun | shombith | 2026-11-26 01:15:01 | 79adc2eacf | 9.85 | 14.07 | 51.55 | 2325 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-4min | shombith | 2026-11-26 01:23:05 | 79adc2eacf | 14.61 | 24.23 | 43.19 | 13448 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | shombith | 2026-11-26 01:27:04 | 79adc2eacf | 11.84 | 16.47 | 39.09 | 14749 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-26 02:56:04 | 0a537d3786 | 20.89 | 28.22 | 47.02 | 30970 | not adopted as a baseline (frame cap active) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-26 07:20:22 | c6d0470c02 | 4.67 | 17.29 | 168.12 | 11256 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 168.12294006347656 (+100%); marker BehaviourUpdate 1.2185 -> 1.6914 ms/frame (+39%); marker CoroutinesDelayedCalls 0.1813 -> 0.5305 ms/frame (+193%); marker LightFauna.Tick.PrismScan 0.13 -> 0.4052 ms/frame (+212%) |
| MinigameGrizzlyCharge\|MinigameGrizzlyCharge | mrglo | 2026-11-26 07:35:31 | 0b161b0e22 | 4.01 | 17.16 | 181.32 | 10697 | REGRESSION (WARN contaminated: frame cap active): gcKB 84.00566864013672 -> 181.32281494140625 (+116%) |
| Voyage\|Voyage | shombith | 2026-11-27 01:45:49 | 325ab7685c | 16.50 | 22.03 | 36.40 | 32227 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-27 03:18:42 | 0ca9f3854a | 24.50 | 37.99 | 76909.33 | 34866 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-29 02:48:11 | 2a43cefe49 | 13.02 | 18.89 | 45.96 | 27453 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-11-29 02:50:19 | - | 3032.40 | 21080.06 | 765.59 | 47361 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Voyage\|Voyage | shombith | 2026-11-29 04:10:40 | 3982937a15 | 27.55 | 50.38 | 45.18 | 40449 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-29 04:34:07 | 6bf9f093fc | 22.83 | 41.60 | 139.96 | 41253 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-29 20:29:33 | 15092b656b | 18.16 | 24.77 | 38.38 | 27496 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-29 21:45:00 | ddc8a4ea44 | 16.84 | 26.03 | 31.75 | 20920 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-11-29 21:53:45 | ddc8a4ea44 | 42.96 | 64.03 | 72.52 | 80215 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-11-30 02:27:18 | 9eac2f7a3b | 30.48 | 31.93 | 49.21 | 6610 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-30 02:28:27 | 9eac2f7a3b | 12.11 | 15.28 | 20.76 | 8027 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-30 04:29:30 | 6f62f3c7c9 | 15.42 | 22.24 | 35.90 | 11379 | not adopted as a baseline (frame cap active) |
| Voyage\|S2 | shombith | 2026-11-30 04:33:32 | 6f62f3c7c9 | 15.51 | 21.79 | 164.44 | 294 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-30 04:35:13 | 6f62f3c7c9 | 28.71 | 64.63 | 83.60 | 24023 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Voyage-slow | shombith | 2026-11-30 04:35:54 | 6f62f3c7c9 | 72.48 | 199.81 | 766.28 | 4916 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-11-30 05:04:11 | 56210dd034 | 12.31 | 18.01 | 21.71 | 12702 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-11-30 05:06:52 | 56210dd034 | 22.17 | 29.97 | 48.46 | 29042 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | shombith | 2026-12-01 00:31:51 | c9fd7f18bc | 11.95 | 18.59 | 20.29 | 6810 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | shombith | 2026-12-01 00:35:54 | c9fd7f18bc | 20.65 | 20.20 | 25.64 | 9007 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | shombith | 2026-12-01 00:36:35 | c9fd7f18bc | 20.80 | 38.05 | 85.15 | 41416 | not adopted as a baseline (frame cap active) |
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
| MinigameHedgerow\|MinigameHedgerow | belac | 2026-12-02 13:00:55 | f9d6591120 | 44.05 | 97.64 | 90.77 | 22706 | not adopted as a baseline (frame cap active) |
| Maelstrom\|SkimRace | belac | 2026-12-02 13:03:41 | f9d6591120 | 6.96 | 13.31 | 45.66 | 1347 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameBreakwater | belac | 2026-12-02 13:05:38 | f9d6591120 | 5.86 | 11.16 | 69.14 | 1388 | not adopted as a baseline (frame cap active) |
| MinigameWaystation\|MinigameWaystation | belac | 2026-12-02 13:07:52 | f9d6591120 | 4.52 | 11.33 | 39.55 | 2496 | REGRESSION (WARN contaminated: frame cap active): marker BehaviourUpdate 0.6375 -> 0.9653 ms/frame (+51%) |
| Maelstrom\|SkimRace-debug | yskha | 2026-12-03 02:33:38 | - | 10.60 | 18.34 | 69.25 | 641 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Maelstrom\|MinigameBreakwater-debug | yskha | 2026-12-03 02:35:36 | - | 10.04 | 18.39 | 56.00 | 872 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameWaystation\|MinigameWaystation-debug | yskha | 2026-12-03 02:37:49 | - | 9.06 | 18.67 | 30.92 | 2040 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameDogFight\|MinigameDogFight | shombith | 2026-12-03 04:57:56 | 607eec5a0b | 9.64 | 15.73 | 20.95 | 10090 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime-debug | yskha | 2026-12-03 04:58:36 | - | 14.38 | 21.62 | 30.81 | 18127 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | shombith | 2026-12-03 05:12:06 | a52fb90b0d | 10.36 | 15.54 | 17.98 | 5189 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameWarpline\|MinigameWarpline-debug | yskha | 2026-12-03 05:16:03 | - | 21.61 | 34.51 | 36.58 | 6624 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Garland | shombith | 2026-12-03 05:16:06 | a52fb90b0d | 10.52 | 15.57 | 18.23 | 5189 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameWarpline\|MinigameWarpline-debug | yskha | 2026-12-03 06:52:23 | - | 19.53 | 31.72 | 26.05 | 5546 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot | belac | 2026-12-03 12:21:03 | d4042aa6a0 | 6.49 | 11.46 | 29.91 | 4660 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | ashle | 2026-12-03 16:00:49 | cc9d654828 | 18.31 | 24.70 | 28.94 | 13297 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameThresherTime\|MinigameThresherTime | belac | 2026-12-03 16:58:44 | 8411a2ee64 | 7.52 | 11.37 | 27.39 | 21004 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | gradi | 2026-12-03 19:06:51 | 8411a2ee64 | 9.99 | 25.33 | 304.20 | 21914 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | gradi | 2026-12-03 19:10:52 | 8411a2ee64 | 8.45 | 21.99 | 298.06 | 23275 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | gradi | 2026-12-03 19:12:16 | 8411a2ee64 | 15.51 | 18.30 | 146.83 | 4933 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime | gradi | 2026-12-03 19:58:41 | 8411a2ee64 | 5.43 | 18.37 | 362.23 | 18999 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Voyage-slow | owner | 2026-12-04 00:53:22 | c415063b26 | 119.85 | 1578.85 | 3396.91 | 1318 | not adopted as a baseline (frame cap active) |
| MinigameRegatta\|MinigameRegatta | owner | 2026-12-04 01:18:00 | c415063b26 | 6.43 | 27.18 | 256.89 | 792 | REGRESSION (WARN contaminated: frame cap active): gcKB 38.86630630493164 -> 256.88568115234375 (+561%); marker UniTaskLoopRunnerPreLateUpdate 0.0011 -> 0.5339 ms/frame (+48436%); marker CoroutinesDelayedCalls 0.1523 -> 0.3913 ms/frame (+157%) |
| MinigameSlingshot\|MinigameSlingshot-debug | yskha | 2026-12-04 01:51:07 | - | 13.78 | 21.06 | 26.31 | 3919 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage | shombith | 2026-12-04 02:17:46 | 726d36e836 | 22.65 | 29.35 | 56.47 | 20811 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-04 04:30:08 | 81f276416b | 50.66 | 70.73 | 167.75 | 44976 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-04 04:30:46 | 81f276416b | 46.88 | 76.09 | 238.58 | 57999 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-04 05:01:35 | a040890cbb | 9.97 | 15.75 | 62.25 | 5215 | not adopted as a baseline (frame cap active) |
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
| MinigameFriction\|S2 | belac | 2026-12-04 10:38:53 | e67e759a3c | 13.92 | 14.46 | 111.46 | 625 | not adopted as a baseline (frame cap active) |
| MinigameFriction\|MinigameFriction | belac | 2026-12-04 10:42:02 | e67e759a3c | 5.98 | 11.80 | 45.55 | 11537 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameScarabScramble | ashle | 2026-12-04 14:59:55 | cc9d654828 | 23.97 | 29.16 | 339.19 | 4746 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | gradi | 2026-12-04 17:30:48 | 3f12138320 | 10.30 | 24.98 | 316.68 | 8003 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | gradi | 2026-12-04 17:33:46 | 3f12138320 | 9.49 | 22.03 | 283.27 | 13991 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | gradi | 2026-12-04 17:37:45 | 3f12138320 | 5.95 | 21.54 | 324.22 | 17582 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime-debug | gradi | 2026-12-04 18:02:43 | - | 10.12 | 22.04 | 61.93 | 15612 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameGorge\|MinigameGorge | belac | 2026-12-05 12:19:04 | 5469d59898 | 5.10 | 11.18 | 48.59 | 2695 | not adopted as a baseline (frame cap active) |
| MinigameIceShelf\|MinigameIceShelf | belac | 2026-12-05 12:21:56 | 5469d59898 | 6.25 | 11.49 | 30.29 | 2645 | not adopted as a baseline (frame cap active) |
| MinigameDenBuilder\|MinigameDenBuilder | belac | 2026-12-05 12:24:47 | 5469d59898 | 6.07 | 11.78 | 37.50 | 1885 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Menu_Main-slow | owner | 2026-12-05 14:39:46 | 797b063df5 | 375.50 | 401.51 | 334.79 | 4717 | invalid: not compared - ERROR  on battery, and the main thread waited 139 ms a frame (45% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Maelstrom\|Maelstrom-slow | owner | 2026-12-05 14:40:40 | 797b063df5 | 122.63 | 330.41 | 246.39 | 193 | invalid: not compared - ERROR  on battery, and the main thread waited 162 ms a frame (78% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameFulmen\|MinigameFulmen-slow | owner | 2026-12-05 14:42:45 | 797b063df5 | 158.68 | 400.99 | 2334.93 | 1203 | invalid: not compared - ERROR  on battery, and the main thread waited 263 ms a frame (66% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameFulmen\|MinigameFulmen | owner | 2026-12-05 14:44:25 | 797b063df5 | 340.03 | 401.41 | 200.14 | 3728 | invalid: not compared - ERROR  on battery, and the main thread waited 317 ms a frame (80% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameDustup\|MinigameDustup-debug | gradi | 2026-12-05 15:43:09 | - | 15.98 | 29.68 | 24.99 | 27591 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSnap\|MinigameSnap-debug | gradi | 2026-12-05 15:49:25 | - | 7.96 | 21.26 | 81.80 | 26145 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSnap\|MinigameSnap | owner | 2026-12-05 15:49:47 | 8191f62d0e | 21.40 | 38.54 | 267.27 | 2344 | invalid: not compared - ERROR  on battery, and the main thread waited 53 ms a frame (61% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameSnap\|MinigameSnap | yskha | 2026-12-06 02:19:31 | a167109b56 | 5.99 | 17.60 | 103.67 | 2262 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSerpentHood\|MinigameSerpentHood | belac | 2026-12-07 16:06:30 | 75421943c9 | 3.44 | 10.78 | 63.92 | 7864 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameUndertow\|MinigameUndertow | belac | 2026-12-07 16:20:11 | 75421943c9 | 9.93 | 14.90 | 23.94 | 16889 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameSerpentHood-debug | gradi | 2026-12-07 17:59:23 | - | 28.31 | 47.11 | 398.19 | 7870 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSerpentHood\|MinigameSerpentHood-debug | gradi | 2026-12-07 19:06:33 | - | 5.47 | 17.68 | 97.49 | 7810 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameUndertow\|MinigameUndertow-debug | gradi | 2026-12-07 19:20:09 | - | 11.71 | 22.56 | 47.21 | 16975 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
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
| MinigameKelpwood\|MinigameKelpwood-debug | gradi | 2026-12-08 15:07:42 | - | 9.04 | 21.88 | 74.32 | 2937 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigamePodHunt\|MinigamePodHunt-debug | gradi | 2026-12-08 15:33:14 | - | 18.11 | 25.49 | 32.63 | 18245 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameUndertow\|MinigameUndertow-debug | gradi | 2026-12-08 15:35:44 | - | 20.65 | 31.57 | 45.76 | 18767 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameKelpwood\|MinigameKelpwood | shombith | 2026-12-09 01:37:52 | 7bf311c346 | 10.20 | 16.55 | 24.28 | 3442 | not adopted as a baseline (frame cap active) |
| MinigameTapestry\|MinigameTapestry | shombith | 2026-12-09 01:44:14 | 7bf311c346 | 7.93 | 12.36 | 19.58 | 1501 | not adopted as a baseline (frame cap active) |
| MinigameGlasshouse\|MinigameGlasshouse | shombith | 2026-12-09 01:46:55 | 7bf311c346 | 11.07 | 16.37 | 24.20 | 3875 | not adopted as a baseline (frame cap active) |
| MinigameShockfront\|MinigameShockfront | shombith | 2026-12-09 01:58:05 | 7bf311c346 | 17.39 | 26.08 | 23.10 | 19970 | not adopted as a baseline (frame cap active) |
| MinigamePodHunt\|MinigamePodHunt | shombith | 2026-12-09 02:03:25 | 7bf311c346 | 18.95 | 26.35 | 33.48 | 18354 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameUndertow\|MinigameUndertow | shombith | 2026-12-09 02:05:55 | 7bf311c346 | 20.89 | 30.18 | 48.70 | 18851 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-09 03:41:58 | 82e00ab684 | 13.70 | 22.07 | 23.98 | 8482 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | shombith | 2026-12-10 00:53:09 | 696eb22ae7 | 9.13 | 13.72 | 19.47 | 6693 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameBrittleStarTime | shombith | 2026-12-10 01:21:38 | f981726b85 | 17.50 | 18.24 | 238.97 | 5270 | not adopted as a baseline (frame cap active) |
| MinigameThresherTime\|MinigameThresherTime | shombith | 2026-12-10 01:24:20 | f981726b85 | 11.92 | 18.17 | 29.35 | 20544 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | belac | 2026-12-10 09:19:40 | e67e759a3c | 9.55 | 15.75 | 36.27 | 13492 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | owner | 2026-12-10 23:18:48 | 5243667c66 | 47.21 | 197.88 | 398.22 | 77498 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameSlingshot | yskha | 2026-12-10 23:22:57 | 7454ee78e0 | 8.13 | 17.97 | 183.25 | 360 | not adopted as a baseline (frame cap active) |
| MinigameCorona\|MinigameCorona | owner | 2026-12-10 23:52:07 | 5243667c66 | 20.49 | 63.38 | 195.16 | 8516 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameCorona-slow | owner | 2026-12-10 23:53:51 | 5243667c66 | 343.80 | 1652.75 | 3679.73 | 5307 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | owner | 2026-12-11 00:08:32 | 5243667c66 | 9.21 | 29.19 | 192.44 | 625 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|MinigameSkimRace-slow | owner | 2026-12-11 00:12:10 | 5243667c66 | 15.15 | 23.39 | 74.79 | 690 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-11 15:37:02 | ce530747aa | 28.59 | 60.22 | 69.11 | 9462 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slower-debug | gradi | 2026-12-11 19:09:04 | - | 104.90 | 122.97 | 38.60 | 25475 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameRedline\|MinigameRedline-slow | yskha | 2026-12-12 05:03:02 | ce530747aa | 250.70 | 292.42 | 221.13 | 32369 | not adopted as a baseline (frame cap active) |
| MinigameBreakwater\|MinigameBreakwater | yskha | 2026-12-12 05:05:27 | ce530747aa | 8.63 | 18.05 | 69.13 | 9235 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|S2-1min | yskha | 2026-12-12 06:26:37 | 332f962ace | 14.73 | 55.98 | 239.66 | 2223 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slower-debug | gradi | 2026-12-12 16:52:15 | - | 103.84 | 208.27 | 38.89 | 23968 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|Menu_Main-slow | yskha | 2026-12-12 22:47:39 | b5ac34888b | 133.44 | 219.12 | 701.93 | 155 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|Menu_Main-slow | yskha | 2026-12-12 23:33:44 | b5ac34888b | 22.63 | 88.12 | 208.04 | 378 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSlingshot\|MinigameSlingshot | yskha | 2026-12-12 23:35:23 | b5ac34888b | 10.96 | 28.24 | 115.74 | 553 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot | yskha | 2026-12-13 01:39:41 | 67526790a6 | 26.89 | 32.24 | 21.85 | 3610 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | yskha | 2026-12-13 01:42:44 | - | 62.48 | 71.56 | 52.51 | 7617 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | yskha | 2026-12-13 03:05:44 | 9af656f905 | 45.21 | 50.89 | 38.38 | 8688 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | yskha | 2026-12-13 03:06:41 | 9af656f905 | 52.58 | 59.48 | 38.85 | 10294 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | yskha | 2026-12-13 03:08:48 | 9af656f905 | 63.44 | 69.08 | 42.36 | 13151 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): cpuBusyMs 11.583251953125 -> 63.436767578125 (+448%); p95Ms 15.22900390625 -> 69.0844955444336 (+354%); gcKB 20.374347686767578 -> 42.35805130004883 (+108%); marker PlayerLoop 11.5601 -> 62.9183 ms/frame (+444%); marker BehaviourUpdate 2.2361 -> 52.1409 ms/frame (+2232%); marker Inl_UniversalRenderTotal 1.5724 -> 2.2765 ms/frame (+45%); marker LateBehaviourUpdate 0.7454 -> 1.6209 ms/frame (+117%); marker Physics.Simulate 0.0866 -> 0.5269 ms/frame (+508%); marker CoroutinesDelayedCalls 0.0957 -> 0.386 ms/frame (+303%) |
| MinigameRiposte\|MinigameRiposte-slow-debug | gradi | 2026-12-13 03:10:04 | - | 194.87 | 216.92 | 2024.66 | 1689 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Garland | yskha | 2026-12-13 03:12:50 | 9af656f905 | 74.74 | 84.28 | 41.72 | 16144 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): cpuBusyMs 13.767739295959473 -> 74.74307250976562 (+443%); p95Ms 67.50150299072266 -> 84.28340148925781 (+25%); gcKB 31.3652400970459 -> 41.718902587890625 (+33%); marker PlayerLoop 13.7399 -> 73.8984 ms/frame (+438%); marker BehaviourUpdate 2.5217 -> 62.234 ms/frame (+2368%); marker UGUI.Rendering.UpdateBatches 0.8188 -> 1.9618 ms/frame (+140%); marker CoroutinesDelayedCalls 0.2016 -> 1.8319 ms/frame (+809%); marker LightFauna.Tick.PrismScan 0.1389 -> 1.4727 ms/frame (+960%); marker LightFauna.Feed 0.0227 -> 1.1935 ms/frame (+5158%); marker Physics.Simulate 0.186 -> 0.6469 ms/frame (+248%); marker LOD.Sweep 0.0274 -> 0.2279 ms/frame (+732%) |
| MinigameBreach\|MinigameBreach-slow-debug | gradi | 2026-12-13 03:16:30 | - | 194.29 | 206.25 | 2241.87 | 3017 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBreach\|MinigameBreach-debug | gradi | 2026-12-13 03:17:34 | - | 174.30 | 203.64 | 2157.57 | 2831 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBreach\|MinigameBreach-slow-debug | gradi | 2026-12-13 03:19:52 | - | 164.09 | 176.62 | 1899.10 | 2402 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameRiposte\|MinigameRiposte-slow-debug | gradi | 2026-12-13 03:53:54 | - | 161.49 | 177.59 | 2115.55 | 1042 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | yskha | 2026-12-13 04:29:53 | 8e1c680a9a | 11.19 | 18.78 | 43.86 | 7478 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | yskha | 2026-12-13 04:32:54 | 8e1c680a9a | 9.74 | 18.79 | 50.01 | 15272 | REGRESSION (WARN contaminated: frame cap active): p95Ms 15.22900390625 -> 18.79230499267578 (+23%); gcKB 20.374347686767578 -> 50.00926208496094 (+145%); marker Inl_UniversalRenderTotal 1.5724 -> 2.1447 ms/frame (+36%) |
| Menu_Main\|Garland | yskha | 2026-12-13 04:36:54 | 8e1c680a9a | 11.31 | 18.27 | 39.41 | 19642 | REGRESSION (WARN contaminated: frame cap active, Game view unfocused): gcKB 31.3652400970459 -> 39.41413497924805 (+26%); marker UGUI.Rendering.UpdateBatches 0.8188 -> 1.8697 ms/frame (+128%) |
| MinigameSlingshot\|MinigameSlingshot-debug | yskha | 2026-12-13 21:58:09 | - | 7.35 | 17.89 | 42.72 | 4291 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | yskha | 2026-12-13 22:33:11 | - | 53.32 | 81.70 | 39.23 | 55784 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Garland | owner | 2026-12-14 00:01:33 | 33c6cc595c | 22.81 | 75.29 | 49.90 | 18316 | REGRESSION (WARN contaminated: frame cap active): cpuBusyMs 10.338772773742676 -> 22.81150245666504 (+121%); p95Ms 22.80489730834961 -> 75.29299926757812 (+230%); marker PlayerLoop 12.32 -> 23.0448 ms/frame (+87%); marker UGUI.Rendering.UpdateBatches 3.5317 -> 5.6902 ms/frame (+61%); marker BehaviourUpdate 1.7693 -> 4.0381 ms/frame (+128%); marker CoroutinesDelayedCalls 0.1594 -> 1.5685 ms/frame (+884%); marker LightFauna.Tick.PrismScan 0.0977 -> 1.3291 ms/frame (+1260%); marker LateBehaviourUpdate 0.8621 -> 1.2721 ms/frame (+48%); marker LightFauna.Feed 0.0298 -> 0.5062 ms/frame (+1599%) |
| MinigameTrawl\|MinigameTrawl | owner | 2026-12-14 00:05:33 | 33c6cc595c | 12.66 | 26.45 | 33.90 | 7102 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameShatterplane\|MinigameShatterplane-slow-debug | gradi | 2026-12-14 04:18:00 | - | 173.62 | 220.11 | 2276.47 | 7663 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-14 04:33:22 | - | 166.07 | 187.50 | 2104.85 | 5520 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-14 04:37:26 | - | 28.54 | 60.68 | 380.37 | 914 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameJoust_Gameplay\|MinigameJoust_Gameplay-slow-debug | gradi | 2026-12-14 04:42:33 | - | 152.56 | 168.56 | 2292.67 | 2516 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameJoust_Gameplay\|MinigameJoust_Gameplay-slow-debug | gradi | 2026-12-14 04:44:29 | - | 156.72 | 182.86 | 2455.82 | 2530 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-14 04:45:39 | - | 150.23 | 172.53 | 2014.53 | 5380 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-12-14 11:16:25 | 11b8433540 | 11.68 | 17.87 | 26.45 | 11421 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-14 11:47:15 | 11b8433540 | 10.09 | 14.47 | 21.64 | 18898 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera, Game view unfocused): gcKB 16.043190002441406 -> 21.640422821044922 (+35%); marker Inl_UniversalRenderTotal 1.6261 -> 2.5128 ms/frame (+55%); marker BehaviourUpdate 1.5177 -> 2.0808 ms/frame (+37%); marker CoroutinesDelayedCalls 0.0084 -> 0.3495 ms/frame (+4061%) |
| MinigameBroodRush\|S2-4min | belac | 2026-12-14 12:36:29 | 11b8433540 | 6.35 | 10.80 | 194.69 | 630 | not adopted as a baseline (frame cap active) |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-12-14 12:38:02 | 11b8433540 | 10.79 | 15.70 | 34.01 | 13641 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-14 14:19:00 | 11b8433540 | 8.13 | 11.43 | 18.92 | 8254 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-14 14:22:00 | 11b8433540 | 8.10 | 11.35 | 17.90 | 11261 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | belac | 2026-12-14 14:26:00 | 11b8433540 | 8.93 | 12.49 | 18.31 | 12924 | improved (WARN contaminated: frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-14 15:13:53 | 11b8433540 | 11.04 | 17.41 | 43.19 | 36530 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-14 15:16:54 | 11b8433540 | 14.60 | 31.44 | 23.33 | 40824 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-14 17:24:43 | - | 11.16 | 22.58 | 50.40 | 7209 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-14 17:27:43 | - | 11.94 | 22.57 | 43.37 | 11406 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-14 17:31:42 | - | 15.14 | 23.05 | 28.42 | 20162 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-14 17:50:08 | - | 57.37 | 89.98 | 47.76 | 37774 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |

**Amoebius marker run (allocations are the gate; milliseconds are watched):**

- `SkimRace|I2|3p`: REGRESSION - PoolRefill.Squirrel Prism allocates 8.908 -> 21.707 KB/frame (+144%); VesselImpactor.AcceptImpactee allocates 3.412 -> 3.915 KB/frame (+15%); new allocating marker Vessel.Prism.CreateBlock: 3.759 KB/frame; new allocating marker Prism.Destroy.EffectRequest: 0.387 KB/frame; SkimmerImpactor.AcceptImpactee allocates 0.069 -> 0.13 KB/frame (+88%); PoolActivate.Squirrel Prism allocates 0.726 -> 1.616 KB/frame (+123%); new allocating marker Fauna.Boid.Update: 0.135 KB/frame; Prism.Create.SpatialBind allocates 0.159 -> 0.344 KB/frame (+116%); PoolRefill.FastGrowPrism allocates 0.693 -> 0.776 KB/frame (+12%); LOD.Sweep allocates 0.493 -> 0.768 KB/frame (+56%); new allocating marker UIThemeLive.Sweep: 0.31 KB/frame; Prism.Create.SOAPRaise allocates 0.278 -> 0.614 KB/frame (+121%); new allocating marker CrystalChargeArcs.Schedule: 0.051 KB/frame; new allocating marker UIThemeLive.Sweep.Collect: 0.31 KB/frame; SnowChanger.RenderMeshInstanced allocates 0 -> 1.523 KB/frame (n/a); new allocating marker Prism.CreationQueue.Drain: 0.112 KB/frame; new allocating marker CrystalChargeArcs.Sleep: 0.05 KB/frame
  - top game allocators (KB/frame): `PoolRefill.Squirrel Prism` 21.71, `VesselImpactor.AcceptImpactee` 3.92, `Vessel.Prism.CreateBlock` 3.76, `PoolActivate.Squirrel Prism` 1.62, `SnowChanger.RenderMeshInstanced` 1.52, `PoolRefill.FastGrowPrism` 0.78
  - engine shim, not the game (`Docs/perf/amoebius_known.json`): CrystalDepthPrisms.LateUpdate 2.97 KB/frame - MaterialPropertyBlock.SetVectorArray(Vector4[]) clones the array on every call in Amoebius
  - engine shim, not the game (`Docs/perf/amoebius_known.json`): CrystalChargeArcs.LateUpdate 0.05 KB/frame - Mesh.SetVertices(List)/SetUVs(List<Vector4>)/SetTriangles(List) copy their lists into fres

<!-- perf_hunt:end -->
