# Phone bench: the reference phone and how to measure on it

**Reference phone: Samsung Galaxy Z Fold 8** (Garrett, 2026-12-09). Performance work is ranked by milliseconds
saved on THIS phone's frame (the reorient of 2026-12-09: "phone frame + approximation tier"). Garrett has one and
runs the phone steps; nothing below needs a command typed on the phone except the HUD console.

Scenarios (the same keys as `Docs/perf/baselines.json` and `PerfAutoCapture`): **S2 Lattice** (Menu_Main, 8 min),
**Skim Race I2** (90 s), **S5 Wildlife Liberation** (2 min), **Switchback I2** (90 s).

## 1. The build

A development APK of the branch under test (`/androidbuild <branch>` on Gbox; `DeviceLogCapture` and the HUD's
console are in development builds only). Install with `adb install -r <apk>`. Fold 8 notes: measure with the phone
**unfolded** (the inner screen is the larger fill cost) and say so in the result; keep it on power, screen on, and
let it sit 2 minutes between runs (a tile GPU throttles; `thermalStatus` in the samples says when it did).

## 2. The frame budget (one pass per scenario)

Play each scenario past its capture time. The editor-style capture is taken and kept by itself
(`capture_<scene>_*.json`, with CPU, GPU, draws, triangles, markers and the spindle LOD census), and every session
is kept on the phone. Then plug the phone into the PC and run (or ask Claude on the PC to "check my phone reports"):

```
python3 Tools/Perf/android_logs_report.py ingest --user gradi
```

That moves them to `bugledger-android/gradi`, where any session reads them. The budget is built from those files.

## 3. An on-device A/B (paired, counterbalanced, in one world)

In the HUD console (development build), in the scene under test, once it has grown:

```
freeze on
ab "<command for A>" "<command for B>" 20 6
```

`ab` alternates the arms in ABBA rounds and writes `ab_<scene>_<time>.json` / `.txt` to the diagnostics folder
(`ABComparison`, `DiagnosticsHUD`). The ingest above carries them to the data branch with the captures.

### First A/B: the spindle LOD (Docs/SPINDLE_LOD.md §4, never measured)

In S2 Lattice after 8 minutes:

```
freeze on
ab "spindlelod near" "spindlelod on" 20 6
```

A holds every limb on its near braid (what `lodEnabled = false` would draw), B is the LOD as shipped. Bodies keep
their depth material in both arms. Report: GPU ms and CPU ms per arm, the delta with its error bar, draws and
triangles, `thermalStatus`, folded or unfolded. Run it twice.

## 4. What we have so far (before the Fold 8)

The only phone data is Yash's Galaxy M36 (Mali-G68, Vulkan, 2340x1080, Quality Medium), one 9-minute session on
2026-11-02 (`bugledger-android/yskha`). Menu_Main (Garland) ran at about 50 fps against a 60 target and was
**GPU-bound**: GPU ~19 ms, CPU busy 11.6 ms, 363 draws, 135 SetPass, 790k triangles; URP render 4.9 ms,
BehaviourUpdate 2.3 ms, UGUI UpdateBatches 1.8 ms, LateBehaviourUpdate 1.1 ms. Thermal status was 2 for most of
the session, so these numbers are partly throttled. The census at capture: 2,371 spindle limbs (near 4, mid 1,
braid 1,115, low 953, thread 298; 2,354 far ones instanced).
