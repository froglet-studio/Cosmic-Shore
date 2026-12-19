# Slingshot (Stoat) performance, I1-I4 (2026-12-04)

Yash, 2026-12-04: "check the performances of the last stoat slingshot games we played, I wanna have good performance in
all the intensity levels, let's optimize the vessel and its abilities and game modes environments for better
performance." The rules kept: the same game, cheaper (no fewer prisms, trails, creatures or crystals, nothing switched
off); the Stoat's swing and its reticle look and play exactly as they did (Yash, 2026-12-04: final).

## 1. What was played (Yash's records, 2026-12-02/03)

Thirty-nine Slingshot flights (`HumanFlightRecorder`, `bugledger/yskha`), 17 at I4 and 22 at I1. **Nobody played I2
or I3**, so no recorded number exists for them. Three HUD captures, all in Yash's editor with **Debug code** (C# about 5x
slower than Release) and the editor **capped at 75 fps** (`gfx.Fps` 75, VSync), so frame time is the cap, not the game:
CPU busy is the measure.

| Capture (12-03) | Intensity | Before or after #2552 | CPU busy ms | p95 frame | p99 | max | `BlackHole.Tick` avg / p95 | `BoxContacts` avg / p95 / max | GC KB/frame | prisms |
|---|---|---|---|---|---|---|---|---|---|---|
| 02:02 | I4 | before | 13.98 | 31.6 | 38.1 | 46.9 | 3.95 / 17.1 | 3.20 / 16.4 / 31.9 | 29.7 | 4,207 |
| 06:25 | I1 | before | 10.64 | 22.4 | 27.5 | 43.1 | 1.55 / 7.3 | 1.37 / 7.0 / 16.9 | 29.5 | 1,161 |
| 18:47 | I1 | after | 8.93 | 18.8 | 19.7 | 24.2 | 0.80 / 1.6 | 0.47 / 1.1 / 3.2 | 36.6 | 2,161 |

#2552 (the box pass in Burst, 12-03) took the I1 spikes out: `BoxContacts` p95 7.0 -> 1.1 ms. **No I4 capture exists
after #2552.** Loading the scene took 4.5-5.8 s at I4 with a 1.8-2.0 s worst frame. The log also warns that the Stoat's
crystal hull fusions are not baked and are solved at run time (FrogletTools > Vessels > Wiring > Bake Crystal Hull
Fusions).

## 2. The bench: the same race at I1-I4, on this machine

A Slingshot race with the AI on all three seats, launched by `ModeSmokeLauncher` in a batchmode editor
(`A:\CosmicShoreBuild\worktree`, bleeding-edge `d4042aa6a0`). The HUD's own `capture <label> 15` runs 15 s after the
scene loads. The code and the 75 cap are the same as Yash's editor: its I1 CPU busy 8.61 ms matches his 8.93. GPU time
reads 0 in batchmode. Every race ran to its end (52-62 game seconds, no errors). `ModeSmoke` marks each one "failed"
for a single exception at boot: Vivox has no server offline. Records are in `B:\CosmicShoreBuild\runs\slingshot_perf_1204\` (`caps\`, `logs\`, `harness\`).

Each run is one 15 s capture of a different race; the AI's line decides how often the holes fill, so a marker moves
±0.3 ms between runs of the same code. "Before" is bleeding-edge `d4042aa6a0`; "after" adds the reticle fix and the new
markers. The AI never builds the reticle, so the after-runs re-measure the race and do not show the fix (section 3 does).

| Intensity | Run | CPU busy ms | p95 frame | p99 | max | `BlackHole.Tick` avg / p95 / max | `BoxContacts` avg / p95 (frames) | UGUI batches | GC KB/frame (batchmode) | prisms |
|---|---|---|---|---|---|---|---|---|---|---|
| I1 | before | 8.61 | 17.45 | 24.38 | 75.3 | 1.21 / 2.41 / 21.6 | 0.58 / 1.77 (37 %) | 0.68 | 238 | 2,611 |
| I1 | after | 8.90 | 17.38 | 18.42 | 56.5 | 0.88 / 1.54 / 10.7 | 0 (holes never filled) | 0.69 | 185 | 2,331 |
| I2 | before | 8.30 | 17.37 | 17.67 | 36.4 | 1.10 / 2.19 / 3.9 | 0.53 / 1.61 (44 %) | 0.59 | 250 | 2,852 |
| I2 | after | 7.77 | 17.21 | 17.64 | 48.1 | 1.02 / 2.03 / 3.3 | 0.46 / 1.52 | 0.58 | 297 | 2,826 |
| I3 | before | 7.90 | 17.13 | 17.55 | 45.6 | 1.08 / 1.93 / 4.0 | 0.52 / 1.40 (44 %) | 0.55 | 278 | 3,240 |
| I3 | after | 7.88 | 17.14 | 17.63 | 37.3 | 0.79 / 1.40 / 3.9 | 0.02 / 0 | 0.57 | 290 | 3,391 |
| I4 | before | 7.85 | 17.12 | 17.86 | 69.5 | 0.85 / 1.70 / 14.8 | 0.09 / 1.21 (7 %) | 0.59 | 283 | 4,126 |
| I4 | after | 7.99 | 17.23 | 17.63 | 42.0 | 1.04 / 2.02 / 3.2 | 0.44 / 1.50 | 0.55 | 280 | 4,663 |

The frame time is the 75 fps cap (13.3 ms) everywhere. The game's CPU is 7.8-8.9 ms a frame at every intensity, inside
the 12.5 ms an 80 fps frame allows, in Debug code. The single spikes (37-75 ms) are the editor's own frames in
batchmode, the same at every intensity. With the new markers, the box pass's main-thread stages read Movers 0.14-0.15 and
Boxes 0.13-0.16 ms on average (p95 about 0.5) when the holes fill.

**What costs the most** (bench, before; ms a frame):
- `EditorLoop` 3.0-4.8 ms. This is the editor, not the game.
- `BlackHole.Tick` 0.85-1.21 ms, of which `BoxContacts` 0.09-0.58 ms (on 7-44 % of frames). Inside it are the box
  pass's main-thread stages: Movers 0.14-0.55, Boxes 0.13-0.49 and Candidates 0.09-0.34 (self, Profiler, I1-I2 runs).
- UGUI `UpdateBatches` 0.55-0.68 ms.
- Everything else is small:
  - `StoatRippleExecutor.Update` 0.06-0.10 ms and `StoatSlingExecutor.Update` 0.05 ms (3 Stoats);
  - the Orrery's moving prisms (`Switchback.BlastRun.TickMovers`, I4 only) 0.11-0.17 ms;
  - `Fauna.BodySync` 0.09-0.12 ms and Fulmen idle.
- GC: `diag` reads 238-283 KB a frame in batchmode, but the Profiler's PlayerLoop allocations total about 6 KB a frame.
  The rest is the editor's. The game's own allocations are NetworkMetrics 1.7 KB, pooled prism activation 1-1.6 KB, and
  fauna and crystal spawns. Yash's editor read 30-37 KB a frame.
- The swing reticle is the local pilot's only, so AI seats never build it, and the bench cannot show it. Section 3
  measures it separately.

## 3. The fixes (same game, cheaper)

**1. The swing reticle's lattice is built once per hole, not every frame** (`StoatSwingReticle`). With two holes up, the
reticle rebuilt about 1,120 lattice tubes (7 lines x 20 samples, three-sided tubes, up to about 13k vertices) from scratch every
frame. That meant per-sample trig, `Mathf.Exp`, normalisation and cross products. A hole's position, laid direction and
reach do not change while it is up (`StoatSlingExecutor`), so the geometry is the same every frame. Now it is computed
once per hole and its config. Each frame only the colour (the pilot's distance glow) is applied and the cached
vertices copied. The tube ring's cos/sin are precomputed. The mesh is **bit-for-bit the same**:
`StoatSwingReticleCacheTests` compares the vertices, normals, colours and triangles against the old code (kept verbatim
in the test) over 900 frames of four seeded flights.

Measured with `StoatSwingReticleCacheTests.Bench_OneTick_FreshVersusCached` in a batchmode editor with Debug code (the
same as Yash's editor). Both holes are up within reach, a trigger moves every frame so the fan shows, and the mesh is
8,460 vertices. **One `Tick`: 1.83 -> 0.81 ms (2.3x)**, repeated at 1.84 -> 0.83. That is about a millisecond a frame
back for the human Stoat pilot whenever a hole is up. The rest of the 0.81 ms is the forecast (`PredictSwing`, up to six
runs a frame while the fan shows), the path and fan tubes, and the mesh upload.

**Tried and not kept: the box pass reusing a moving prism's box.** In a hole, a moving body's neighbours are mostly
other moving bodies. The Movers stage had already read their boxes from their transforms, and the Boxes stage read them
again. Reusing that read found the same contacts (`PrismBoxPassTests` passed), but the same seeded hole crowds measured
the same in both runs, before then after: 3.95 / 5.70 / 2.90 / 4.06 ms a pass, then 3.80 / 5.87 / 3.66 / 3.95. That is
noise, not a win, so the change was reverted.

New markers in `diag`'s defaults so the next capture names these costs without the Profiler: `PrismBoxPass.Movers`,
`PrismBoxPass.Boxes`, `StoatSwingReticle.Tick`, `StoatSwingReticle.Upload`, `Switchback.BlastRun.TickMovers`,
`Fulmen.Tick`, `Fulmen.Burn`.

## 4. What is left, and what needs a decision

Settings, not code (Yash's call, no design change):
- The editor caps the game at 75 fps (`gfx.Fps` 75 with VSync on a 143 Hz monitor). Raise the cap in Settings, or
  80-100 fps cannot show.
- The editor runs Debug code. Switch it to Release (bottom-right bug icon) to measure; C# is about 5x faster.
- `PlatformProfile_Desktop.maxTargetFrameRate` is 60, so auto-detect caps every new desktop player at 60.

Remaining costs that would need a design decision (none were changed):
- None found at these intensities. In this bench every intensity's game CPU is 7.8-8.9 ms a frame in Debug code,
  under the 12.5 ms that 80 fps allows, and the biggest single game cost is the gravity field at about 1 ms.
- Not measured: I4 with a human pilot filling both holes (the 02:02 pre-#2552 case). The AI fills the holes on 0-44 % of
  frames, varying from race to race. A human-played I4 capture on Yash's PC after #2552 is the check (checklist).
