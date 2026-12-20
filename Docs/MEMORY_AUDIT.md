# Memory Audit — runtime + asset/build footprint

Companion to `PERFORMANCE_OPTIMIZATION.md`, which covers frame cost (it lists this doc as lever
**L7**). This one covers **what the game holds**, in two halves that fail differently: runtime
memory (first EDITOR readings 2026-09-22 — a build reading is still owed) and the asset/build
footprint (measured 2026-09-09 against `78a95259f`).

> **Provenance.** Authored on `origin/Ys-merge-2026-09-07` (`78a95259f`), a branch
> that was **abandoned**, and recovered onto `origin/bleeding-edge` (`1f160508f`)
> on 2026-09-14. **Every figure in §2 describes `78a95259f`, not this tree** — the
> findings are about import settings rather than raw size, so they are very likely
> still true, but re-measure before quoting a megabyte number. §1's readings were taken on
> `claude/bold-fermi-54nlts` (base `1f160508f`) in the Editor.

---

## 1. Runtime memory — first readings (Editor, 2026-09-22)

Read off `DiagnosticsHUD` (F7 → Advanced) during the perf sessions. **These are Editor numbers:
the Managed heap and Unity-allocated rows include the Editor's own memory**, so they overstate a
player build. They are recorded so a build reading has something to be compared with, not to be
quoted as the game's footprint. Device: 32,697 MB RAM · 11,996 MB VRAM.

| Scenario | Prism entities | GC / frame (live row) | Managed | Unity alloc | Reserved (% RAM) | Gfx driver |
|---|---:|---:|---:|---:|---:|---:|
| Lattice boot world | 24,243 | 18.6 KB | 1,566 MB | 1,344 MB | 2,854 MB (9%) | 449 MB |
| Lattice boot world | 30,285 | 27.0 KB | 1,627 MB | 1,280 MB | 1,911 MB (6%) | 455 MB |
| Lattice boot world (+ stress cloud) | 33,114 | — | 1,716 MB | — | 2,031 MB | — |
| Lattice boot world, spindles hidden | 49,116 | 20.0 KB | 1,732 MB | 1,676 MB | 2,893 MB (9%) | 455 MB |
| Lab scene, `grid` 47³ | 103,823 | — | 1,790 MB | 1,886 MB | 2,633 MB | — |

What they say, with the Editor caveat attached:

- **Nothing here is near a limit on this machine** (≤ 9% of RAM). The question for a 1.5–2 GB
  managed heap is the COLLECTION cost it implies on the main thread, not the footprint.
- **Reserved does not track prism count** (1,911 → 2,893 MB across similar populations): it
  moves with session history. Look for a climb that does not come back down, in a build.
- The GC row is a one-frame sample. The averaged gameplay figure is **154.5 KB/frame** in the
  Profiler (`PERFORMANCE_OPTIMIZATION.md` §1, lead 4).

**Still owed:** the same table from a **Development build** (the HUD works there), for S1–S5 of
`PERFORMANCE_OPTIMIZATION.md` §3.1.

Add alongside them, since nothing surfaces these today:

- **Pool footprint** — `GenericPoolManager` buffer depths × prefab cost.
- **`PrismSpatialIndex` NativeArray high-water** — the packed arrays scale with
  `_highWaterMark`, which is also what the four sync scans in lever L5 iterate
  (`Docs/archive/PERFORMANCE_LOG_2026.md` §4 Tier 1 #1).
  One number explains both a memory figure and a frame cost.
- **`PrismRenderService.LiveEntityCount`**.

**Why Lattice is the interesting case** (scenario S2 — it is no longer the boot world on
bleeding-edge, Garland is, but it is still the heaviest cell a player can pick): the Lattice cell reaches
~63,360 prism colliders + 1,080 heart colliders at cap over ~7 minutes
(`Docs/ECOSYSTEM.md:6172`, `:6236`). Reserved memory that climbs and does not
come back down after the population stabilises is the thing to look for.

### 1.1 The editor climbs per scene visited and never gives it back (2026-12-19)

Read from the automatic captures (`allocMB` = `Profiler.GetTotalAllocatedMemoryLong`, Unity's whole native heap,
the editor's own included; `perf_capture_report.py` called it "managed MB" until 2026-12-19).

- **One laptop (owner's: RTX 4050 Laptop, Core Ultra 9, 32 GB, Unity 6000.4.11f1), 2026-10-31:** the menu at
  1,194 MB at 12:05, then each minigame visited added 300-500 MB (BurrowRun, Slingshot, Hijack, ThresherTime,
  WrasseRun), and the same menu read 5,470 MB at 13:49. 10-20: 1,179 -> 6,021 MB in 113 min. 11-19: up to 10,112 MB.
  Every capture from 12-02 on reads 6-8.5 GB, with Windows at 83-93 % memory load and Memory Compression busy.
- **It is not scene objects:** the renderer count goes back to the same value in the menu each time (16.6k at 12:05,
  15.6k at 13:49). It is memory the scene change does not free.
- **Other editors on 6000.3.17f1 (the pinned version):** 1.2-3.1 GB (Ashley, Gradi, Shombith, Yash), Caleb 3-6 GB
  (3,082 -> 5,833 MB in 21 min on 12-08). Owner runs 6000.4.11f1, not the pinned 6000.3.17f1, and has since October,
  so the version is not proven to be the cause; it is the one difference no other machine shares.
- **The likely mechanism:** play mode runs without a domain reload (`EditorSettings` `m_EnterPlayModeOptions: 3`), so
  statics live across Play sessions, and `HideFlags.DontSave` / `HideAndDontSave` include `DontUnloadUnusedAsset`, so
  a runtime mesh, material or texture made with them is freed by nothing but an explicit `Destroy`. 58 runtime sites
  make such assets. One confirmed leak of this kind: `CrystalEdgeArcMeshBaker.ResetCache` clears its cache of baked
  meshes at every Play start without destroying them (a few MB per Play session, not the gigabytes).
- **What names the rest:** every capture now carries a `memory` object (`MemoryCensus`): managed heap, graphics
  driver, count and MB per asset type split into loaded-from-file and runtime-made, the 10 largest runtime-made
  groups by name, editor uptime and Play sessions since scripts reloaded. Two captures of one long editor session
  show which name multiplies. `perf_capture_report.py` prints it as section 5.

Until then, a long editor session is the cause of a slow, memory-starved laptop editor: restart the editor before a
capture that is meant to measure the game.

---

## 2. Asset / build footprint — measured

`Assets/` totals **1,383 MB**. By extension, largest first:

| Type | Size | Verdict |
|---|---|---|
| `.png` | **449 MB** (1,367 files) | Breadth, not a few whales — see §2.2 |
| `.wav` | **220 MB** | **Import settings are the finding** — see §2.1 |
| `.a` | **208 MB** | FMOD platform libs — see §2.3 |
| `.mp4` | **171 MB** (43 files) | Menu previews — see §2.4 |
| `.fbx` | **69 MB** | `SparrowModel4.fbx` alone is 30 MB |
| `.prefab` | **45 MB** | `SpawnedSegments.prefab` alone is 24 MB |
| `.dll` | 41 MB | |
| `.mp3` | 41 MB | |
| `.asset` | 23 MB | |

> **Measure this with a path-safe walk, not `find | xargs du`.** Many of these
> filenames contain spaces (`cosmic shore chill time 3.wav`) and one contains
> a non-ASCII character. An earlier pass used `xargs`, which word-split the
> paths, missed all four music tracks and reported the audio finding as ~5% of
> its real size.

### 2.1 Audio — the four music tracks are the whole finding

| File | Size | `loadType` | `compressionFormat` | `quality` | `loadInBackground` | `3D` |
|---|---|---|---|---|---|---|
| `cosmic shore chill time 3.wav` | 54.8 MB | **0** | 1 | **1** | 0 | **1** |
| `cosmic shore 3 chalres.wav` | 50.5 MB | **0** | 1 | **1** | 0 | **1** |
| `COSMIC SHORE 2 TUNE.wav` | 40.2 MB | **0** | 1 | **1** | 0 | **1** |
| `cosmic shore 3 looped 1.wav` | 36.4 MB | **0** | 1 | **1** | 0 | **1** |

**181.9 MB, and every setting is wrong for music:**

- `loadType: 0` is **DecompressOnLoad** — fully resident PCM.
- `compressionFormat: 1` (Vorbis) at `quality: 1` is near-lossless, so it
  barely compresses.
- `loadInBackground: 0` — decoded on the loading thread.
- `3D: 1` — **on music**, which pays spatialisation for a stereo bed.

All four are referenced through `_SO_Assets/Songs/*.asset`, so they ship.

**Project-wide: 200 of 214 audio clips are DecompressOnLoad**, of which 10 are
over 1 MB (the four above, `FTUE/Sound FX/TypeEffect_LaterToBeRemoved.wav` at
4.4 MB, four NiceVibrations haptic samples, one SFX).

**The fix is an import-settings pass, not code:** Streaming + quality ~0.5–0.7 +
background load + 2D on the music; and a sweep of the remaining
DecompressOnLoad clips, where anything over ~200 KB wants CompressedInMemory.

### 2.2 Textures — 449 MB spread thin

Only **three** files are ≥4 MB, so there is no top-10 list to cut:

- `_Graphics/Texture/bkgrd_normal.png` — **15.2 MB**
- Two more at 7.4 and 7.1 MB, both in
  `_Graphics/Texture/Noise Texture Collection (Angelo)/`

That noise folder holds a cluster of 7 MB files. **Audit it for reference count
first** — a noise texture collection is exactly the kind of asset that ships
whole when two files are used.

Otherwise the work is per-import: max size, compression format, and whether
each file is referenced at all. 1,367 files is a sweep, not a decision.

**Texture streaming is OFF in all five quality tiers**
(`streamingMipmapsActive: 0` on Very Low / Low / Medium / High / Very High)
with `streamingMipmapsMemoryBudget: 512` already configured. Switching it on is
one field per tier and the budget is already authored.

### 2.3 FMOD platform libraries — 244 MB, most of it unshippable anyway

| Platform | Size |
|---|---|
| html5 | 77.7 MB (**two SDK versions present: 2.0.19 and 3.1.8**) |
| visionos | 45.6 MB |
| ios | 45.1 MB |
| tvos | 39.7 MB |
| win | 21.1 MB |
| uwp | 15.1 MB |

Unity excludes non-target platform plugins from a build, so this is mostly
**repo weight rather than build weight** — but it is 244 MB of clone time on
every machine and every CI runner. The html5 duplicate (two full SDK versions)
is the one clear redundancy; confirm which the project targets before removing
either.

### 2.4 Video — 171 MB of menu previews

43 `.mp4` files; `_Graphics/Video/Minigames/RampagePreview.mp4` is 16.5 MB on
its own. **The question is whether they belong in the build at all** — the
arcade card's preview window now stands the mode's real arena
(`Docs/ModePreview/`), and `SO_Game.PreviewClip` is documented as deleted. If
nothing references them, this is the single largest one-line saving available.

### 2.5 Two more, both single-line

- **`SparrowModel4.fbx` is 30 MB** and `SpawnedSegments.prefab` is 24 MB. Worth
  understanding before touching anything smaller.
- **Standalone defaults to quality tier 0 ("Very Low")** —
  `m_PerPlatformDefaultQuality: Standalone: 0`. Flagged in
  `Docs/archive/PERFORMANCE_LOG_2026.md` §0.2 and still untouched.

---

## 3. Addressables — a project, not a tweak

**No Addressables package is installed** (zero matches in
`Packages/manifest.json`). Everything above ships in the player or in
`Resources`.

Adopting it would change how audio, video and textures are loaded and is the
structural answer to most of §2 — but it is a project with a migration plan, a
build-pipeline change and a testing burden. **Scope it; do not start it as part
of a perf pass.**

---

## 4. Priority

Ordered by saving per hour of work:

1. **Audio import settings** — 182 MB, one afternoon, no code, no risk.
2. **Video reference audit** — up to 171 MB, and the answer may be "delete the
   folder".
3. **Texture streaming ON** — one field × 5 tiers, budget already authored.
4. **The noise-texture folder's reference count** — bounded, likely large.
5. **FMOD html5 duplicate SDK** — repo weight only; confirm the target first.
6. **Everything else** waits on the runtime numbers in §1, because a build-size
   win and a runtime-memory win are different problems and only §1 tells you
   which one you have.
