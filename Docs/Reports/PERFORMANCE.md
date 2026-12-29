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

_Last sweep: 2026-12-27T12:24:22Z (`python3 Tools/Build/perf_hunt.py sweep`). Baselines: `Docs/perf/baselines.json` (editor captures), `Docs/perf/amoebius_baselines.json` (Amoebius markers)._

**Static gates:** all OK

| Gate | Result |
|---|---|
| mathf params alloc | OK - mathf-params-alloc check: OK (3503 files) |
| burst MathF (swarm pose) | OK - burst pose gate: OK |
| burst MathF (substrate) | OK - burst substrate gate: OK |
| console logging | OK - console-logging check: 0 PROBLEM(S) (3467 files) |
| per-frame allocation scan | OK - 59 finding(s) (update 1, yield-new-in-loop 46, yield-null loops 12) - was 78 |

**Editor captures sent to Claude from the editor:** 276 on 662 branch(es)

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
| MinigameReefbuild\|MinigameReefbuild | belac | 2026-12-05 12:16:34 | 5469d59898 | 8.26 | 10.80 | 25.21 | 2295 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameGorge\|MinigameGorge | belac | 2026-12-05 12:19:04 | 5469d59898 | 5.10 | 11.18 | 48.59 | 2695 | not adopted as a baseline (frame cap active) |
| MinigameIceShelf\|MinigameIceShelf | belac | 2026-12-05 12:21:56 | 5469d59898 | 6.25 | 11.49 | 30.29 | 2645 | not adopted as a baseline (frame cap active) |
| MinigameDenBuilder\|MinigameDenBuilder | belac | 2026-12-05 12:24:47 | 5469d59898 | 6.07 | 11.78 | 37.50 | 1885 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSerpentHood\|MinigameSerpentHood | belac | 2026-12-07 16:06:30 | 75421943c9 | 3.44 | 10.78 | 63.92 | 7864 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameUndertow\|MinigameUndertow | belac | 2026-12-07 16:20:11 | 75421943c9 | 9.93 | 14.90 | 23.94 | 16889 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-08 01:16:17 | e84f008646 | 29.33 | 55.40 | 125.01 | 50621 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-08 01:22:06 | e84f008646 | 46.33 | 74.75 | 178.99 | 82227 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | shombith | 2026-12-08 03:13:45 | 0f4dbb3775 | 30.72 | 52.36 | 79.24 | 46287 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | shombith | 2026-12-08 03:14:59 | 0f4dbb3775 | 56.83 | 120.11 | 157.43 | 65894 | not adopted as a baseline (frame cap active) |
| MinigameKelpwood\|MinigameKelpwood | belac | 2026-12-08 12:07:48 | 7bf311c346 | 7.05 | 10.87 | 34.06 | 3427 | not adopted as a baseline (frame cap active) |
| MinigameTapestry\|MinigameTapestry | belac | 2026-12-08 12:14:09 | 7bf311c346 | 6.29 | 10.90 | 45.00 | 2131 | not adopted as a baseline (frame cap active) |
| MinigameGlasshouse\|MinigameGlasshouse | belac | 2026-12-08 12:16:50 | 7bf311c346 | 6.52 | 11.76 | 34.51 | 4301 | not adopted as a baseline (frame cap active) |
| MinigameFlitstrike\|MinigameFlitstrike | belac | 2026-12-08 12:23:28 | 7bf311c346 | 8.35 | 13.09 | 152.16 | 11043 | not adopted as a baseline (frame cap active) |
| MinigameShockfront\|MinigameShockfront | belac | 2026-12-08 12:27:59 | 7bf311c346 | 10.99 | 16.72 | 38.19 | 20400 | not adopted as a baseline (frame cap active) |
| MinigamePodHunt\|MinigamePodHunt | belac | 2026-12-08 12:33:20 | 7bf311c346 | 12.79 | 18.88 | 44.36 | 18445 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameUndertow\|MinigameUndertow | belac | 2026-12-08 12:35:50 | 7bf311c346 | 17.20 | 24.51 | 86.44 | 21609 | not adopted as a baseline (frame cap active) |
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
| MinigameFriction\|MinigameFriction | belac | 2026-12-10 09:15:43 | e67e759a3c | 4.93 | 11.04 | 56.49 | 8036 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | belac | 2026-12-10 09:19:40 | e67e759a3c | 9.55 | 15.75 | 36.27 | 13492 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-10 23:04:23 | 68979ae2f8 | 9.68 | 18.39 | 37.37 | 7813 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-10 23:17:19 | 7454ee78e0 | 10.33 | 18.48 | 32.56 | 8022 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage-slow | owner | 2026-12-10 23:18:48 | 5243667c66 | 47.21 | 197.88 | 398.22 | 77498 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-10 23:20:19 | 7454ee78e0 | 10.73 | 18.44 | 29.19 | 11584 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameSlingshot | yskha | 2026-12-10 23:22:57 | 7454ee78e0 | 8.13 | 17.97 | 183.25 | 360 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameSlingshot | local | 2026-12-10 23:22:57 | 7454ee78e0 | 8.13 | 17.97 | 183.25 | 360 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot | local | 2026-12-10 23:37:56 | 18e2df615d | 6.95 | 17.65 | 62.14 | 3300 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-10 23:51:03 | 18e2df615d | 21.26 | 32.47 | 27.17 | 8829 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameCorona\|MinigameCorona | owner | 2026-12-10 23:52:07 | 5243667c66 | 20.49 | 63.38 | 195.16 | 8516 | not adopted as a baseline (frame cap active) |
| Menu_Main\|MinigameCorona-slow | owner | 2026-12-10 23:53:51 | 5243667c66 | 343.80 | 1652.75 | 3679.73 | 5307 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-10 23:54:03 | 18e2df615d | 19.48 | 26.96 | 23.39 | 13928 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|SkimRace | owner | 2026-12-11 00:08:32 | 5243667c66 | 9.21 | 29.19 | 192.44 | 625 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|MinigameSkimRace-slow | owner | 2026-12-11 00:12:10 | 5243667c66 | 15.15 | 23.39 | 74.79 | 690 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-11 00:19:56 | 4977046d41 | 9.02 | 18.12 | 60.18 | 7616 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-11 00:22:55 | 4977046d41 | 12.24 | 19.35 | 73.34 | 13702 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | local | 2026-12-11 00:26:58 | 4977046d41 | 14.70 | 29.17 | 25.34 | 14733 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | local | 2026-12-11 00:29:44 | 4977046d41 | 13.84 | 34.92 | 30.31 | 9162 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | local | 2026-12-11 00:32:42 | 4977046d41 | 9.87 | 18.70 | 39.16 | 13791 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | local | 2026-12-11 00:36:43 | 4977046d41 | 12.05 | 19.52 | 22.37 | 18524 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-11 15:20:27 | ce530747aa | 9.63 | 13.50 | 25.33 | 11600 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSwitchback\|Switchback | belac | 2026-12-11 15:28:37 | ce530747aa | 8.28 | 11.99 | 31.91 | 21434 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameSwitchback-slow | belac | 2026-12-11 15:29:58 | ce530747aa | 17.95 | 90.07 | 86.48 | 1531 | not adopted as a baseline (frame cap active) |
| MinigameRedline\|MinigameRedline | belac | 2026-12-11 15:31:51 | ce530747aa | 8.54 | 14.03 | 44.72 | 22157 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameRedline-slow | belac | 2026-12-11 15:33:04 | ce530747aa | 165.00 | 248.26 | 585.55 | 1834 | not adopted as a baseline (frame cap active) |
| MinigameBreakwater\|MinigameBreakwater | belac | 2026-12-11 15:35:26 | ce530747aa | 6.26 | 11.51 | 38.03 | 9269 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | belac | 2026-12-11 15:37:02 | ce530747aa | 28.59 | 60.22 | 69.11 | 9462 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-12 04:50:57 | ce530747aa | 53.12 | 63.42 | 51.11 | 9538 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 04:51:35 | ce530747aa | 64.27 | 75.07 | 53.47 | 13050 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSwitchback\|Switchback | local | 2026-12-12 04:58:37 | ce530747aa | 11.16 | 18.82 | 55.51 | 21543 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameSwitchback-slow | local | 2026-12-12 04:59:55 | ce530747aa | 36.24 | 131.39 | 336.95 | 849 | not adopted as a baseline (frame cap active) |
| MinigameRedline\|MinigameRedline | local | 2026-12-12 05:01:53 | ce530747aa | 12.46 | 20.05 | 63.77 | 22127 | not adopted as a baseline (frame cap active) |
| MinigameRedline\|MinigameRedline-slow | local | 2026-12-12 05:03:02 | ce530747aa | 250.70 | 292.42 | 221.13 | 32369 | not adopted as a baseline (frame cap active) |
| MinigameBreakwater\|MinigameBreakwater | yskha | 2026-12-12 05:05:27 | ce530747aa | 8.63 | 18.05 | 69.13 | 9235 | not adopted as a baseline (frame cap active) |
| MinigameBreakwater\|MinigameBreakwater | local | 2026-12-12 05:05:27 | ce530747aa | 8.63 | 18.05 | 69.13 | 9235 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 05:07:14 | ce530747aa | 52.27 | 57.81 | 58.64 | 7527 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 05:10:50 | ce530747aa | 50.37 | 83.58 | 65.48 | 7075 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | local | 2026-12-12 05:11:21 | ce530747aa | 57.51 | 98.56 | 96.70 | 8526 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | local | 2026-12-12 05:14:18 | ce530747aa | 78.88 | 130.96 | 67.17 | 12628 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 05:16:39 | ce530747aa | 53.10 | 84.60 | 109.19 | 8279 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-12 05:17:08 | ce530747aa | 42.76 | 63.16 | 110.26 | 9049 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-12 05:19:54 | ce530747aa | 66.96 | 74.94 | 51.39 | 12041 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot | local | 2026-12-12 05:21:59 | ce530747aa | 8.99 | 19.11 | 83.99 | 3656 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot | local | 2026-12-12 05:52:38 | 332f962ace | 13.63 | 35.92 | 161.93 | 1952 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 06:26:17 | 332f962ace | 52.18 | 60.25 | 45.72 | 6649 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|S2-1min | yskha | 2026-12-12 06:26:37 | 332f962ace | 14.73 | 55.98 | 239.66 | 2223 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|S2-1min | local | 2026-12-12 06:26:37 | 332f962ace | 14.73 | 55.98 | 239.66 | 2223 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|Menu_Main-slow | local | 2026-12-12 06:35:12 | de04bb0949 | 20.57 | 62.12 | 274.78 | 2111 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSlingshot\|MinigameSlingshot | local | 2026-12-12 06:49:08 | 958b436ea4 | 8.07 | 17.46 | 83.21 | 915 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-12 07:17:22 | 958b436ea4 | 13.38 | 47.61 | 65.83 | 7725 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-12 07:20:23 | 958b436ea4 | 15.50 | 23.36 | 63.26 | 12615 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-12 17:26:58 | 2111c8f97f | 46.19 | 51.61 | 40.01 | 8351 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 17:27:38 | 2111c8f97f | 49.98 | 55.49 | 38.85 | 9421 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | local | 2026-12-12 17:30:01 | 2111c8f97f | 60.19 | 67.54 | 39.85 | 12644 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | local | 2026-12-12 17:34:04 | 2111c8f97f | 76.70 | 89.65 | 40.56 | 15764 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 18:05:00 | 2111c8f97f | 50.58 | 61.56 | 40.74 | 8624 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | local | 2026-12-12 18:05:30 | 2111c8f97f | 53.37 | 61.80 | 38.46 | 9444 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | local | 2026-12-12 18:07:52 | 2111c8f97f | 13.31 | 18.72 | 26.43 | 13059 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | local | 2026-12-12 18:11:53 | 2111c8f97f | 13.65 | 19.29 | 25.58 | 15314 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-12 21:44:35 | 542a32aef4 | 45.10 | 50.66 | 38.54 | 8398 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-12 21:45:23 | 542a32aef4 | 50.50 | 56.46 | 38.21 | 9766 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | local | 2026-12-12 21:47:39 | 542a32aef4 | 63.51 | 73.15 | 41.34 | 12929 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | local | 2026-12-12 21:51:43 | 542a32aef4 | 75.73 | 83.51 | 47.27 | 16508 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | local | 2026-12-12 22:35:32 | b5ac34888b | 17.02 | 56.35 | 40.17 | 8256 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-12 22:38:32 | b5ac34888b | 14.02 | 19.69 | 24.80 | 12007 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | local | 2026-12-12 22:42:33 | b5ac34888b | 17.95 | 29.12 | 25.68 | 15113 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|Menu_Main-slow | yskha | 2026-12-12 22:47:39 | b5ac34888b | 133.44 | 219.12 | 701.93 | 155 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|Menu_Main-slow | local | 2026-12-12 22:47:39 | b5ac34888b | 133.44 | 219.12 | 701.93 | 155 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-12 23:30:01 | b5ac34888b | 14.56 | 51.07 | 30.52 | 7978 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-12 23:33:00 | b5ac34888b | 13.02 | 18.08 | 23.87 | 11309 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|Menu_Main-slow | yskha | 2026-12-12 23:33:44 | b5ac34888b | 22.63 | 88.12 | 208.04 | 378 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSlingshot\|Menu_Main-slow | local | 2026-12-12 23:33:44 | b5ac34888b | 22.63 | 88.12 | 208.04 | 378 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSlingshot\|MinigameSlingshot | yskha | 2026-12-12 23:35:23 | b5ac34888b | 10.96 | 28.24 | 115.74 | 553 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot | local | 2026-12-12 23:35:23 | b5ac34888b | 10.96 | 28.24 | 115.74 | 553 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-13 00:48:18 | 67526790a6 | 50.64 | 57.27 | 45.08 | 8732 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-13 00:48:47 | 67526790a6 | 55.26 | 61.52 | 45.18 | 10074 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-13 00:51:15 | 67526790a6 | 10.71 | 18.61 | 36.90 | 14110 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | local | 2026-12-13 00:55:16 | 67526790a6 | 12.02 | 18.21 | 31.26 | 18213 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slower | local | 2026-12-13 00:58:29 | 67526790a6 | 40.16 | 43.62 | 54.79 | 4831 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|SkimRace | local | 2026-12-13 01:06:30 | 67526790a6 | 6.13 | 15.98 | 79.83 | 1316 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-13 01:20:00 | 67526790a6 | 56.78 | 68.29 | 48.02 | 8141 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|Menu_Main-slower | local | 2026-12-13 01:32:14 | 67526790a6 | 7.50 | 16.63 | 88.41 | 1036 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|MinigameSkimRace-slow | local | 2026-12-13 01:35:22 | 67526790a6 | 65.28 | 73.44 | 29.80 | 14782 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-13 01:36:19 | 67526790a6 | 61.02 | 71.58 | 52.85 | 7228 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSlingshot\|MinigameSlingshot | local | 2026-12-13 01:39:41 | 67526790a6 | 26.89 | 32.24 | 21.85 | 3610 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | yskha | 2026-12-13 01:42:44 | - | 62.48 | 71.56 | 52.51 | 7617 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-1min | local | 2026-12-13 03:05:44 | 9af656f905 | 45.21 | 50.89 | 38.38 | 8688 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slow | local | 2026-12-13 03:06:41 | 9af656f905 | 52.58 | 59.48 | 38.85 | 10294 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|S2-4min | local | 2026-12-13 03:08:48 | 9af656f905 | 63.44 | 69.08 | 42.36 | 13151 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameRiposte\|MinigameRiposte-slow-debug | gradi | 2026-12-13 03:10:04 | - | 194.87 | 216.92 | 2024.66 | 1689 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Garland | local | 2026-12-13 03:12:50 | 9af656f905 | 74.74 | 84.28 | 41.72 | 16144 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameBreach\|MinigameBreach-slow-debug | gradi | 2026-12-13 03:16:30 | - | 194.29 | 206.25 | 2241.87 | 3017 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBreach\|MinigameBreach-debug | gradi | 2026-12-13 03:17:34 | - | 174.30 | 203.64 | 2157.57 | 2831 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBreach\|MinigameBreach-slow-debug | gradi | 2026-12-13 03:19:52 | - | 164.09 | 176.62 | 1899.10 | 2402 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameRiposte\|MinigameRiposte-slow-debug | gradi | 2026-12-13 03:53:54 | - | 161.49 | 177.59 | 2115.55 | 1042 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | local | 2026-12-13 04:29:53 | 8e1c680a9a | 11.19 | 18.78 | 43.86 | 7478 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-13 04:32:54 | 8e1c680a9a | 9.74 | 18.79 | 50.01 | 15272 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | local | 2026-12-13 04:36:54 | 8e1c680a9a | 11.31 | 18.27 | 39.41 | 19642 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|MinigameShatterplane-debug | gradi | 2026-12-13 13:23:53 | - | 62.59 | 132.27 | 932.36 | 7455 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|MinigameHeadlong-debug | gradi | 2026-12-13 13:26:06 | - | 147.63 | 180.31 | 3342.60 | 2182 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | local | 2026-12-13 20:41:21 | - | 12.17 | 17.79 | 33.27 | 7857 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | local | 2026-12-13 20:44:21 | - | 13.18 | 19.47 | 30.71 | 13496 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | local | 2026-12-13 20:48:21 | - | 14.93 | 25.44 | 30.43 | 17443 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot-debug | local | 2026-12-13 21:58:09 | - | 7.35 | 17.89 | 42.72 | 4291 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | yskha | 2026-12-13 22:33:11 | - | 53.32 | 81.70 | 39.23 | 55784 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameTrawl\|MinigameTrawl | owner | 2026-12-14 00:05:33 | 33c6cc595c | 12.66 | 26.45 | 33.90 | 7102 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-bench | gradi | 2026-12-14 02:23:50 | 80d73e5b99 | 84.18 | 107.58 | 52.16 | 17266 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameDepthCharge\|MinigameDepthCharge-debug | gradi | 2026-12-14 02:36:35 | - | 196.25 | 278.99 | 2541.44 | 6968 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|SkimRace-bench | gradi | 2026-12-14 02:38:40 | 80d73e5b99 | 17.01 | 35.00 | 52.71 | 4660 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameWildlifeLiberation\|MinigameWildlifeLiberation-slow-debug | gradi | 2026-12-14 02:40:45 | - | 89.93 | 117.31 | 78.98 | 15693 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameWildlifeLiberation\|S5-bench | gradi | 2026-12-14 02:41:56 | 80d73e5b99 | 74.51 | 98.07 | 60.69 | 16162 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSwitchback\|Switchback-bench | gradi | 2026-12-14 02:44:34 | 80d73e5b99 | 32.13 | 103.09 | 42.55 | 5348 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameHeadlong\|MinigameHeadlong-slow-debug | gradi | 2026-12-14 03:18:08 | - | 167.25 | 191.78 | 2550.60 | 3615 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameHeadlong\|MinigameHeadlong-slow-debug | gradi | 2026-12-14 03:21:34 | - | 167.64 | 192.31 | 2483.30 | 3601 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|MinigameShatterplane-debug | gradi | 2026-12-14 03:52:09 | - | 148.85 | 212.04 | 3205.61 | 6235 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameDepthCharge\|MinigameDepthCharge-slow-debug | gradi | 2026-12-14 04:06:44 | - | 173.09 | 227.09 | 1981.12 | 5820 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameShatterplane\|MinigameShatterplane-slow-debug | gradi | 2026-12-14 04:10:45 | - | 166.46 | 192.55 | 2281.26 | 6820 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameDepthCharge\|MinigameDepthCharge-slow-debug | gradi | 2026-12-14 04:12:36 | - | 178.64 | 231.89 | 2195.25 | 5962 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameShatterplane\|MinigameShatterplane-slow-debug | gradi | 2026-12-14 04:18:00 | - | 173.62 | 220.11 | 2276.47 | 7663 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameJoust_Gameplay\|MinigameJoust_Gameplay-slow-debug | gradi | 2026-12-14 04:42:33 | - | 152.56 | 168.56 | 2292.67 | 2516 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameJoust_Gameplay\|MinigameJoust_Gameplay-slow-debug | gradi | 2026-12-14 04:44:29 | - | 156.72 | 182.86 | 2455.82 | 2530 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameBroodRush\|S2-4min | belac | 2026-12-14 12:36:29 | 11b8433540 | 6.35 | 10.80 | 194.69 | 630 | not adopted as a baseline (frame cap active) |
| Voyage\|S2-4min-debug | gradi | 2026-12-15 02:26:42 | - | 12.17 | 23.17 | 83.43 | 2608 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|S2-1min-debug | gradi | 2026-12-15 18:40:55 | - | 31.80 | 54.18 | 229.37 | 3268 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Garland | owner | 2026-12-15 23:10:45 | 4a1f39c8ae | 73.01 | 163.84 | 51.45 | 20258 | invalid: not compared - ERROR  on battery, and the main thread waited 37 ms a frame (35% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| MinigameLandslide\|MinigameLandslide-slow | owner | 2026-12-15 23:35:50 | 4a1f39c8ae | 64.04 | 243.69 | 135.91 | 17910 | invalid: not compared - ERROR  on battery, and the main thread waited 66 ms a frame (43% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Menu_Main\|Garland | owner | 2026-12-15 23:48:56 | 4a1f39c8ae | 16.96 | 26.11 | 32.00 | 29002 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): cpuBusyMs 10.338772773742676 -> 16.96377182006836 (+64%); marker PlayerLoop 12.32 -> 16.9441 ms/frame (+38%); marker Inl_UniversalRenderTotal 2.0078 -> 3.3304 ms/frame (+66%); marker BehaviourUpdate 1.7693 -> 3.0452 ms/frame (+72%); marker CoroutinesDelayedCalls 0.1594 -> 0.4127 ms/frame (+159%) |
| MinigamePerchRun\|MinigamePerchRun | shombith | 2026-12-16 03:40:06 | f206a81909 | 2.33 | 7.49 | 63.81 | 0 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|S2-1min | shombith | 2026-12-16 22:26:09 | 1988fd599f | 24.86 | 28.48 | 115.40 | 153 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|Garland | belac | 2026-12-17 12:02:43 | ac06f34959 | 8.52 | 12.93 | 34.20 | 15429 | REGRESSION (WARN contaminated: frame cap active): gcKB 16.043190002441406 -> 34.20168685913086 (+113%) |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-12-17 16:14:34 | 02895116cc | 7.04 | 11.91 | 35.61 | 9804 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Menu_Main-slower-debug | gradi | 2026-12-18 03:19:09 | - | 152.21 | 316.28 | 158.87 | 11805 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slower-debug | gradi | 2026-12-18 03:43:02 | - | 122.39 | 211.90 | 148.50 | 14043 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min | belac | 2026-12-18 10:20:04 | eb8892fb78 | 9.62 | 13.38 | 33.71 | 13499 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameBroodRush\|MinigameBroodRush | belac | 2026-12-18 10:25:02 | eb8892fb78 | 6.52 | 11.69 | 32.50 | 8721 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | belac | 2026-12-18 11:01:32 | 608d4c83f4 | 7.47 | 12.01 | 26.68 | 36317 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | belac | 2026-12-18 11:04:36 | 608d4c83f4 | 11.07 | 16.80 | 21.87 | 39110 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Yggdra | belac | 2026-12-18 11:08:33 | 608d4c83f4 | 11.76 | 17.05 | 21.39 | 41693 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameBroodRush\|MinigameBroodRush-debug | gradi | 2026-12-18 20:57:47 | - | 10.93 | 22.10 | 44.96 | 807 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | local | 2026-12-19 00:20:14 | 608d4c83f4 | 12.51 | 19.24 | 44.12 | 7937 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-19 00:23:13 | 608d4c83f4 | 12.10 | 19.06 | 46.50 | 9965 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | yskha | 2026-12-19 00:27:13 | 608d4c83f4 | 13.86 | 20.38 | 47.82 | 12043 | REGRESSION (WARN contaminated: frame cap active): gcKB 31.3652400970459 -> 47.818382263183594 (+52%); marker UGUI.Rendering.UpdateBatches 0.8188 -> 2.1218 ms/frame (+159%) |
| Menu_Main\|Garland | local | 2026-12-19 00:27:13 | 608d4c83f4 | 13.86 | 20.38 | 47.82 | 12043 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min-debug | local | 2026-12-19 01:32:05 | - | 11.85 | 19.91 | 52.70 | 5589 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot-debug | local | 2026-12-19 01:55:48 | - | 16.60 | 26.14 | 45.71 | 1262 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|S2-1min-debug | gradi | 2026-12-19 02:15:24 | - | 27.78 | 68.59 | 309.37 | 4089 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot-build | local | 2026-12-19 14:18:56 | unknown | 23.74 | 31.98 | 5689.22 | 1206 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameSlingshot\|MinigameSlingshot-build | local | 2026-12-19 14:23:19 | unknown | 19.16 | 28.75 | 3525.20 | 1158 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|S2-1min-build | local | 2026-12-19 14:25:14 | unknown | 122.86 | 292.00 | 4259.31 | 6566 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|S2-1min-build | local | 2026-12-19 14:29:15 | unknown | 82.31 | 94.34 | 2989.25 | 7459 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|S2-4min-build | local | 2026-12-19 14:32:15 | unknown | 127.54 | 148.42 | 5807.14 | 12009 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|S2-1min | owner | 2026-12-19 21:41:33 | cffe50cdfb | 364.85 | 400.68 | 134.66 | 7101 | invalid: not compared - ERROR  on battery, and the main thread waited 211 ms a frame (59% of it) for the GPU to present - a laptop throttles its GPU and CPU on battery; fps and frame ms here are the machine's, not the game's. Plug in and re-capture (the markers still RANK the game's CPU cost) |
| Voyage\|Voyage | owner | 2026-12-19 21:43:23 | cffe50cdfb | 9.21 | 30.67 | 60.10 | 441 | not adopted as a baseline (frame cap active) |
| MinigameWindrow\|MinigameWindrow | owner | 2026-12-19 22:09:22 | cffe50cdfb | 20.60 | 30.28 | 180.72 | 25399 | not adopted as a baseline (frame cap active) |
| Maelstrom\|MinigameMarionette | owner | 2026-12-19 22:11:26 | cffe50cdfb | 30.89 | 49.47 | 141.75 | 2007 | not adopted as a baseline (frame cap active) |
| MinigameSpearline\|MinigameSpearline-slow | owner | 2026-12-19 22:19:53 | cffe50cdfb | 25.13 | 53.50 | 37.61 | 1493 | not adopted as a baseline (frame cap active) |
| MinigameSpearline\|MinigameSpearline | owner | 2026-12-19 22:20:56 | cffe50cdfb | 19.33 | 22.59 | 21.74 | 2348 | not adopted as a baseline (frame cap active) |
| MinigameSpearline\|MinigameSpearline | owner | 2026-12-19 22:34:49 | cffe50cdfb | 17.74 | 23.98 | 26.84 | 2659 | not adopted as a baseline (frame cap active) |
| Voyage\|Voyage | owner | 2026-12-19 23:03:06 | cffe50cdfb | 15.48 | 27.78 | 32.19 | 27378 | not adopted as a baseline (frame cap active) |
| MinigameSlingshot\|MinigameSlingshot-build | local | 2026-12-20 13:38:07 | unknown | 2.10 | 16.67 | 673.19 | 0 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|S2-1min-build | local | 2026-12-20 13:40:19 | unknown | 25.96 | 16.67 | 337.42 | 0 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|S2-1min-build | local | 2026-12-20 13:40:24 | unknown | 25.29 | 16.67 | 335.73 | 0 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameSlingshot\|MinigameSlingshot-build | yskha | 2026-12-20 13:41:31 | unknown | 2.27 | 16.67 | 675.68 | 0 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameSlingshot\|MinigameSlingshot-build | local | 2026-12-20 13:41:31 | unknown | 2.27 | 16.67 | 675.68 | 0 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| Menu_Main\|Voyage-slow-debug | gradi | 2026-12-21 02:28:24 | - | 282.99 | 360.17 | 5569.47 | 5037 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-21 02:32:29 | - | 225.40 | 252.60 | 2950.89 | 6616 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Voyage-slow-debug | gradi | 2026-12-21 04:30:53 | - | 318.30 | 626.44 | 5813.75 | 4986 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-21 04:31:27 | - | 223.57 | 265.48 | 2759.83 | 4995 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slower-debug | gradi | 2026-12-21 04:34:07 | - | 190.40 | 219.56 | 2708.67 | 11186 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|S2-4min-debug | gradi | 2026-12-21 13:16:45 | - | 15.58 | 23.59 | 110.73 | 299 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot-debug | gradi | 2026-12-21 13:18:30 | - | 13.19 | 23.95 | 28.83 | 2489 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-21 13:30:22 | - | 9.71 | 24.68 | 34.36 | 5964 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Maelstrom\|Maelstrom-slow | owner | 2026-12-22 00:19:33 | 064af1c440 | 112.01 | 123.15 | 76.80 | 24617 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameJoust_Gameplay\|MinigameJoust_Gameplay | owner | 2026-12-22 00:21:39 | 064af1c440 | 20.83 | 24.69 | 38.97 | 27773 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-12-22 00:36:09 | 064af1c440 | 65.70 | 70.46 | 37.64 | 12782 | not adopted as a baseline (frame cap active) |
| MinigameRiposte\|MinigameRiposte-slow | owner | 2026-12-22 00:37:17 | 064af1c440 | 39.87 | 67.56 | 40.17 | 1327 | not adopted as a baseline (frame cap active) |
| MinigameFlatline\|MinigameFlatline | owner | 2026-12-22 00:48:41 | 064af1c440 | 62.51 | 66.19 | 31.53 | 2992 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | owner | 2026-12-22 00:53:22 | 064af1c440 | 56.63 | 62.69 | 43.22 | 10923 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min-debug | gradi | 2026-12-22 17:47:04 | - | 12.19 | 22.63 | 46.22 | 13451 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | gradi | 2026-12-22 17:51:04 | - | 13.12 | 23.47 | 36.17 | 20414 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|Menu_Main-slow-debug | gradi | 2026-12-22 18:16:12 | - | 47.71 | 117.01 | 32.24 | 33023 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | local | 2026-12-22 23:27:31 | - | 12.03 | 16.45 | 32.84 | 8540 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | yskha | 2026-12-22 23:30:31 | - | 12.81 | 18.55 | 31.37 | 13679 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | yskha | 2026-12-22 23:34:31 | - | 12.84 | 18.36 | 31.36 | 20567 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSlingshot\|MinigameSlingshot-debug | yskha | 2026-12-22 23:38:41 | - | 7.17 | 18.30 | 41.69 | 769 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameRailrush\|MinigameRailrush-build | local | 2026-12-23 05:11:08 | unknown | 21.91 | 25.21 | 512.54 | 3731 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameRailrush\|MinigameRailrush-build | local | 2026-12-23 05:19:47 | unknown | 23.99 | 29.44 | 716.14 | 3879 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameRailrush\|MinigameRailrush-build | local | 2026-12-23 05:25:11 | unknown | 24.79 | 30.34 | 592.39 | 3800 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameRailrush\|MinigameRailrush-build | yskha | 2026-12-23 05:33:06 | unknown | 23.85 | 34.90 | 1247.77 | 3995 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameRailrush\|MinigameRailrush-build | local | 2026-12-23 05:33:06 | unknown | 23.85 | 34.90 | 1247.77 | 3995 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameRailrush\|MinigameRailrush-build | yskha | 2026-12-23 05:40:25 | unknown | 19.71 | 29.08 | 1148.40 | 4102 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameRailrush\|MinigameRailrush-build | local | 2026-12-23 05:40:25 | unknown | 19.71 | 29.08 | 1148.40 | 4102 | invalid: not compared - ERROR  Burst is disabled - every job runs managed; ERROR  the burst probe job ran MANAGED - the game's jobs are not Burst-compiled; see the burst section |
| MinigameDenBuilder\|Menu_Main-slow | owner | 2026-12-24 01:16:55 | ecdebd9406 | 80.26 | 86.26 | 273.93 | 773 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| MinigameDenBuilder\|MinigameDenBuilder-slow | owner | 2026-12-24 01:17:34 | ecdebd9406 | 67.04 | 71.30 | 100.18 | 875 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| Menu_Main\|S2-1min-debug | yskha | 2026-12-24 02:15:02 | - | 19.00 | 32.67 | 48.15 | 7385 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-4min-debug | yskha | 2026-12-24 02:18:02 | - | 13.52 | 18.60 | 22.23 | 12980 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-debug | yskha | 2026-12-24 02:22:02 | - | 13.94 | 18.96 | 21.83 | 19404 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | yskha | 2026-12-24 02:35:14 | - | 12.37 | 17.68 | 23.85 | 8364 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|SkimRace-debug | yskha | 2026-12-24 02:38:54 | - | 14.74 | 20.90 | 29.96 | 2850 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| MinigameSkimRace\|SkimRace-debug | yskha | 2026-12-24 03:04:39 | - | 13.72 | 19.48 | 21.74 | 1029 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-24 10:32:19 | - | 11.10 | 24.18 | 204.24 | 7760 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-debug | gradi | 2026-12-24 11:02:16 | - | 13.84 | 24.01 | 46.19 | 10395 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slow-debug | gradi | 2026-12-24 11:06:08 | - | 136.57 | 241.99 | 403.86 | 35992 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min-debug | gradi | 2026-12-24 11:14:05 | - | 11.25 | 23.86 | 49.24 | 8679 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-debug | gradi | 2026-12-24 11:19:43 | - | 14.49 | 26.10 | 107.06 | 12733 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slow-debug | gradi | 2026-12-24 11:23:36 | - | 115.93 | 248.72 | 352.09 | 43939 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Voyage\|Voyage-slower-debug | gradi | 2026-12-24 11:28:42 | - | 199.74 | 531.87 | 423.94 | 75661 | invalid: not compared - ERROR  Code Optimization is 'Debug' - C# runs ~5x slower; switch to Release (bug icon, bottom right) and re-capture |
| Menu_Main\|S2-1min | local | 2026-12-24 15:10:25 | 74a95519e8 | 18.58 | 23.60 | 34.97 | 8536 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | bidipta | 2026-12-24 15:11:56 | e44d1386bb | 29.62 | 40.60 | 28.88 | 22474 | not adopted as a baseline (frame cap active, Third Eye / extra camera, Game view unfocused) |
| Menu_Main\|S2-4min | yskha | 2026-12-24 15:13:23 | 74a95519e8 | 22.14 | 27.33 | 25.09 | 17520 | REGRESSION (WARN contaminated: frame cap active, Third Eye / extra camera): cpuBusyMs 11.583251953125 -> 22.135778427124023 (+91%); p95Ms 15.22900390625 -> 27.331300735473633 (+79%); marker PlayerLoop 11.5601 -> 22.0651 ms/frame (+91%); marker UGUI.Rendering.UpdateBatches 4.1482 -> 9.6468 ms/frame (+133%); marker Inl_UniversalRenderTotal 1.5724 -> 3.7584 ms/frame (+139%); marker CoroutinesDelayedCalls 0.0957 -> 0.3283 ms/frame (+243%) |
| Menu_Main\|S2-4min | local | 2026-12-24 15:13:23 | 74a95519e8 | 22.14 | 27.33 | 25.09 | 17520 | not adopted as a baseline (frame cap active, Third Eye / extra camera) |
| MinigameSkimRace\|SkimRace | bidipta | 2026-12-24 15:16:28 | e44d1386bb | 5.85 | 26.70 | 34.45 | 2049 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | yskha | 2026-12-24 15:16:29 | 74a95519e8 | 14.62 | 19.09 | 31.73 | 2131 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | local | 2026-12-24 15:16:29 | 74a95519e8 | 14.62 | 19.09 | 31.73 | 2131 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-1min | local | 2026-12-24 16:28:41 | 2d2a9c5796 | 10.12 | 18.57 | 38.26 | 8383 | not adopted as a baseline (frame cap active) |
| Menu_Main\|S2-4min | local | 2026-12-24 16:31:42 | 2d2a9c5796 | 10.74 | 18.83 | 37.39 | 13633 | not adopted as a baseline (frame cap active, Game view unfocused) |
| Menu_Main\|Garland | bidipta | 2026-12-24 16:33:58 | 2d2a9c5796 | 13.90 | 21.13 | 23.15 | 20083 | not adopted as a baseline (frame cap active) |
| Menu_Main\|Garland | local | 2026-12-24 16:35:42 | 2d2a9c5796 | 11.28 | 18.31 | 33.51 | 20366 | not adopted as a baseline (frame cap active, Game view unfocused) |
| MinigameSkimRace\|SkimRace | yskha | 2026-12-24 16:43:38 | 2d2a9c5796 | 7.41 | 17.68 | 75.10 | 4378 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | local | 2026-12-24 16:43:38 | 2d2a9c5796 | 7.41 | 17.68 | 75.10 | 4378 | not adopted as a baseline (frame cap active) |
| MinigameSkimRace\|SkimRace | bidipta | 2026-12-24 16:43:39 | 2d2a9c5796 | 7.87 | 27.98 | 28.59 | 2380 | not adopted as a baseline (frame cap active) |

<!-- perf_hunt:end -->
