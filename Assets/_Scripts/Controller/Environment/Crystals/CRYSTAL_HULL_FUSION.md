# Crystal → hull fusion

**The crystal's faces come off it and mate with the hull.**

The generic elemental capture (`CrystalCaptureConfigSO`) snatches the crystal, sucks it into the
hull centre, shrinks it to nothing and sprays a husk into the wake. A fusion replaces that, per
**(vessel, element) pair**, with the crystal visibly becoming part of the vessel. It is the hull
counterpart of the Squirrel's omni morph (`R_VesselActions/SQUIRREL_CRYSTAL_MORPH.md`, the omni
cage's panels landing on the boost ring's eight shields) and reads the crystal the same way:
**panels fly, filler is absorbed.**

1. **Peel** (0.16 s) — each of the crystal's solids folds into its outer face, and the 60 faces
   lift off the crystal, where it was taken.
2. **Flight** (0.42 s) — every face flies to its own patch of the hull, swinging out over the patch
   and coming straight DOWN onto it. Faces nearest the hull land first. Colour carries from the
   pickup's lime to the pilot's domain crystal pair.
3. **Mate** (0.30 s) — the faces lie ON the hull's surface, bent to its shape and wearing its
   normals, flare, and the charge discharge runs continuously round each face's outline. The
   pickup sound plays here.
4. **Dissolve** (0.30 s) — they sink a hair into the skin and dissolve.

**Every hull × every element (48 pairs), since 2026-10-08** — all twelve vessels with a hull
model, each with the Charge, Mass, Space and Time crystal. **Nine of them fuse in play today**; the
Termite, Falcon and Shrike initialise no skimmer and the Serpent's is switched off, so their
crystals never reach the fusion with a vessel (§13). The **Butterfly** keeps the generic
capture: its hull mesh is generated at runtime, so there is no asset to solve against. The fleet
work — static hulls, animated crystals, three shader families — is §12. A pair is one entry in
`Resources/CrystalHullFusionConfig`; Squirrel × Charge was the first and the reference.

---

**The mate juice (world-look R1, 2026-12-09, layered on every pair, the fusion itself unchanged):** at the mate the
faces' bright colour flares to the entry's `flareGain` (1.5, was 2.6 on both tones) while the body darkens to the
config's `mateBodyGain` (0.7), and the first face to touch throws `mateSpark`
(`Assets/_Prefabs/LookKit/CrystalFusionMateSpark.prefab`, 5 small shards, 0.22 s) off the skin, in the faces' own
material and colour. A fresnel crystal keeps its dark body (`_tintHoldsDull`). See `Docs/ECOSYSTEM.md` §31.3.

---

## 0. History — why the first cut looked like nothing changed

The first push (`c6e2c698`) moved whole prisms rigidly onto the hull. In play it looked "very
similar to before", and the reason was not the design: **it never ran.** The charge crystal draws
`CrystalEdgeArcMeshBaker`'s twin, which the baker uploads with `markNoLongerReadable: true`. The
fusion checked `isReadable` on the drawn mesh, refused every charge crystal, warned ONCE, and fell
back to the generic capture — which is, by construction, exactly what the pilot saw before.

- Fixed by `CrystalEdgeArcMeshBaker.TryGetReadable`: a readable twin re-baked from the cached
  source, identical channel for channel.
- Lesson: **a fallback to the old effect is indistinguishable from the old effect.** When "it looks
  the same" comes back, check the console for the one-time refusal before tuning anything.

The same playtest note named the target look: *faces come off and mate with the vessel model*, like
the omni → octahedra morph. So the second cut moved from rigid prisms to faces.

**The second cut ran, and was too slow to see.** Playtest: *"it lagged so much the effect was over by
the time the frame caught up."* Every face point was projected onto the hull ON THE MAIN THREAD,
during the pickup, 8 faces a frame through the peel — measured afterwards on the real meshes at
**80 ms warm / 222 ms cold even in .NET** (more in the Editor's Mono), plus a per-pickup hull bake,
surface grid and ~3k native `Transform` calls a frame. The third cut (this one) moves all of it:

| Stage | Before | Now (warm .NET, real meshes) |
|---|---|---|
| face cut + hull layout | main thread, every pickup | **worker thread, once per (hull mesh, crystal mesh)**, ~100 ms, started at vessel spawn |
| per pickup | bake + layout + 60 faces × 51 points projected | **2 ms**: start poses, 60×60 assignment, clone a prototype mesh |
| per frame | 3,060 `TransformPoint` + 16.7k vertices + `RecalculateBounds` | **0.25 ms**: one matrix read per bone, managed maths, 10.4k vertices |

Lesson: **an effect that does its expensive work in the window it animates in is invisible
however correct it is** — the expense eats the window. Anything that depends only on assets
(here: two meshes) is a cache, built before it is needed.

**The fourth cut moves it out of the game.** If the answer depends only on two ASSETS, the cheapest
cache is an asset: **FrogletTools > Vessels > Wiring > Bake Crystal Hull Fusions** solves it at edit time
and ships the answer (§4). The worker of the third cut stays only as the fallback for a missing or
stale bake.

## 1. What flies: panels and filler

`CrystalHullFusionGeometry.BuildPanels`: a solid is a connected piece of the mesh (welded by
position); a face is a solid's triangles joined across welded edges while within 20° of each other
(120 of the charge crystal's 300 side quads are non-planar by 5.2°; its sharpest real crease is
57.5°). Each solid's outermost face is its **panel**; the rest is **filler**, folded into the panel
during the peel. Measured with the shipped code on the charge FBX: **60 panels, every one a
pentagon**, radial alignment ≥ 0.9994.

## 2. Where each face lands

- **Contact:** the outermost outward-facing hull vertex in the direction the crystal came from. At
  EDIT time the patches are spread in the hull's normalised mesh space; at PICKUP, which face takes
  which patch is decided in the WORLD, off the posed patches (§12, fourth playtest) - the renderer's
  transform is never consulted.
- **Patches:** the other 59 are farthest-point sampled over the outward-facing skin, so they sit at
  near-uniform spacing.
- **Match:** each face's target direction is its crystal radial reflected through the contact
  (`WrapDirection`), and faces take patches by the optimal assignment (Hungarian, cost `1 − cos`).

| Measured on the shipped Squirrel FBX | patch gap | face → patch turn (cos), worst / median |
|---|---|---|
| direction straight onto the hull (first attempt) | **0.00** — 9 of 60 on a taken spot, piled on the wing tips | — |
| spread + greedy match | 0.46 | **−0.94** (a face crossing the whole hull) / 0.96 |
| spread + optimal match (shipped) | 0.46–0.48 | **+0.07 – +0.19** / 0.89 |

## 3. How a face lands ON the hull

A flat three-triangle pentagon cannot lie on the Squirrel: its corners sat a **median 0.31 patch
radii off the skin**, and snapping corners to hull vertices left 36% unsnapped (the hull is coarse
low-poly in its flat areas). So the drawn face is **rebuilt as a subdivided fan**
(`FusionTemplate`, 3 levels: 31 points and 45 triangles per pentagon). Every point is laid in the
patch's tangent plane at the patch's size, keeping the face's twist from the crystal, then
**projected onto the closest point of the hull's own triangles** (`HullSurface` — triangles binned
by their bounding boxes, so a big low-poly triangle is found from every cell it spans), wearing the
hull's interpolated normal there.

Shipped code on the real meshes: **1,860 of 1,860 points projected** (3,060/3,060 at the earlier 4
levels), median 0.15 patch radii from laid to surface. The surface query grows its search one ring
of cells at a time and stops as soon as nothing outside can be closer. The subdivided face keeps the charge discharge: each
sub-triangle carries the baker's channel contract with only the outline's segments marked as bolt
edges.

## 4. Solved at edit time, pinned to the bones

### The solve is a property of two assets

Where the faces land depends only on the **hull mesh in its bind pose** and the **crystal mesh** —
never on the pickup — so `CrystalHullFusionGeometry.Solve` takes exactly those, as plain arrays:
the hull's own vertices, normals and triangles, its bind poses (mesh space → each bone's space) and
each vertex's heaviest bone; the crystal's vertices and discharge channels. It cuts the crystal into
faces, builds the drawn template, spreads one patch per face over the hull and lays ONE landed grid
on each patch (face 0's pentagon, scaled) with every point projected onto the skin and pinned
through its bone's bind pose. Point `k` of a patch is where point `k` of ANY face lands — the charge
crystal's 60 faces are one pentagon cut by one template, and the solve refuses (named) a crystal
whose faces differ.

Bind pose, not a runtime pose: pinning a point through `bindposes[b]` is the skinning identity
itself, so `bone.localToWorldMatrix × local` puts it on the posed hull wherever the puppetry has the
bone. A face on a wing stays on the wing while it flaps. Bone index `bones.Length` is the rig's own
space: the skinned renderer, or a static hull's body (§12 "The hulls").

### The bake

**FrogletTools > Vessels > Wiring > Bake Crystal Hull Fusions** (`Editor/CrystalHullFusionBaker.cs`, a
keeper WRITER) runs `Solve` for every config entry and writes
`Assets/_SO_Assets/CrystalHullFusion/<Vessel>_<Element>_HullFusionBake.asset`
(`CrystalHullFusionBakeSO`), pointing the entry's `bake` at it. The asset holds:

- the **solution** — per face start data and the hull layout (~1.9k points);
- the **template mesh** as a sub-asset — the faces as drawn, the charge discharge in UV1-3 and the
  (face, point) bookkeeping packed into the UV0 the charge shader never reads, so the per-vertex
  arrays ride the mesh's compact encoding instead of thousands of YAML lines;
- a **fingerprint** — hull and crystal mesh references, vertex counts, content hashes, the entry's
  `tileFill`/`surfaceLift`, the face subdivision and a solver schema number.

Since schema 2 the template mesh is NOT a sub-asset: it depends on the crystal alone, so it is
written once per element as `<Element>_FusionTemplate.asset` and every vessel's bake for that
element points at it (twelve hulls would otherwise ship twelve copies of the same 10k-vertex mesh,
~1.4 MB each for Charge). A bake carries only its hull's layout.

Re-baking an unchanged input writes an unchanged asset: the solve is deterministic (tested) and the
template mesh is rewritten in place, keeping its file ID. The window lists every entry as
CURRENT / MISSING / STALE / UNRESOLVABLE with the reason, its Validate step fails on anything not
current, and it ships through the standard Validate & Push panel.

### At runtime

With a current bake a pickup does no geometry: it reads the bake (once per session), matches faces
to patches, clones the template mesh. A bake whose cheap fingerprint no longer matches — another
hull, another crystal, a retuned entry, a newer solver — is **stale**: the game warns once naming
the tool, and runs the same `Solve` on a **worker thread** from arrays captured on the main thread
(no `UnityEngine.Object` off it; the main thread polls a volatile flag, never awaits —
`Docs/THREADING.md`). A missing bake does the same. `VesselAnimation.Initialize` calls
`CrystalHullFusion.Prewarm`, which loads the bake — or starts the worker — the moment a listed vessel
spawns. A pickup that beats the worker plays the generic capture.

The content hashes are checked at edit time only (the window and `CrystalHullFusionBakeTests`): a
re-export that keeps both vertex counts is the one change the runtime check does not see.

Needs every hull and crystal mesh CPU-readable for the bake and the fallback: `isReadable: 1` on
every vessel hull FBX and on the Mass, Space and Time crystal FBXs (§12). The Space and Time
crystals also need it at RUNTIME, to read the pose they are holding (§12). The bake's own template
mesh is readable by construction.

## 5. Hook and retirement

`ElementalCrystalImpactor.RunCapture` → `TryFuseOntoHull`: if the config lists
`(vesselStatus.VesselType, crystal element)` and the pair's solution is ready (baked, or the fallback
has landed), `CrystalHullFusion.Begin`
clones the prototype mesh, matches faces to patches, hides the crystal's renderers and draws frame 0
the same frame. The crystal stays alive,
hidden, until the **mate**, when it moves to the contact, plays its pickup sound via
`Crystal.Explode(SuppressHusk = true)` and leaves the cell. Scoring and the element level land at
contact, before any of this. The fusion is pure photons.

Every refusal falls back to the generic capture and **warns once per reason**: no hull, an empty or
stale bake, a crystal with no readable model, a layout the worker could not build, a solution naming
a pin the live rig lacks, a crystal collected by a skimmer with no vessel. A THROW anywhere in the
start or a frame is an ERROR with its stack, once, and the crystal is handed back whole. A layout
still building is not a fault: that pickup plays the generic capture with a verbose line. Every line
is prefixed `[CrystalMorph] [HullFusion]`.

## 6. Why CPU and not the omni morph's shader stamp

- the target **moves** (a skinned hull at flight speed, bone by bone) — a target stamped into a UV
  channel would be stale the frame after it was written;
- the charge shader already spends TEXCOORD1–3 on its discharge;
- it is a **one-shot per pickup** (~1.2 s, ~10.4k vertices a frame), not a standing per-prism cost.

## 7. Files

| File | Role |
|---|---|
| `Controller/Environment/Crystals/CrystalHullFusion.cs` | runtime: bake or worker fallback, per-pickup match, per-frame pose, material; the capture/resolve/mesh helpers the baker shares |
| `Editor/CrystalHullFusionBaker.cs` | **FrogletTools > Vessels > Wiring > Bake Crystal Hull Fusions** — solve at edit time, write the bake, Validate & Push |
| `ScriptableObjects/CrystalHullFusionBakeSO.cs` | the baked solution + template mesh + fingerprint |
| `_SO_Assets/CrystalHullFusion/<Vessel>_<Element>_HullFusionBake.asset` + `<Element>_FusionTemplate.asset` | the tool's output — **not on this branch until the tool has been run and its output pushed** (only Squirrel × Charge's schema-1 bake is, and it now reads stale) |
| `Tests/Editor/CrystalHullFusionBakeTests.cs` | shipped bakes current (stale fails, missing inconclusive); every entry resolves to a readable hull and crystal; the Rhino is a multi-part static rig; the solve is deterministic |
| `Utility/CrystalHullFusionGeometry.cs` | pure: `Solve` — panels, template, patches, layout, assignment, wrap, hull surface, content hash |
| `ScriptableObjects/CrystalHullFusionConfigSO.cs` | per-(vessel, element) entries + beat timing |
| `Resources/CrystalHullFusionConfig.asset` | the opt-in: 12 hulls × 4 elements |
| `ImpactEffects/Impactors/ElementalCrystalImpactor.cs` | `TryFuseOntoHull` / `RetireIntoFusion` |
| `Utility/CrystalEdgeArcMeshBaker.cs` | `TryGetReadable` (the drawn charge mesh is unreadable), `TryGetSource` (a live crystal names the asset a bake is keyed by) |
| `Environment/FlowField/Crystal.cs` | `TryGetDomainCrystalColors` |
| `_Models/Vessel Models/*.fbx.meta` (every hull) + `_Models/{Mass,Time}Crystal*.fbx.meta`, `spacecrystalanim.fbx.meta` | `isReadable: 1` (§12) |
| `Tests/Editor/CrystalHullFusionGeometryTests.cs` | panels, template, surface, layout, patches, assignment, wrap — also RUNS headless |
| `Controller/Animation/VesselAnimation.cs` | `Initialize` → `CrystalHullFusion.Prewarm` |
| `Environment/FlowField/CrystalEdgeArcs.cs` | `PlateCorners` (so a prefab reader asks for the same twin) |
| `Tests/Editor/CrystalHullFusionConfigTests.cs` | beats, slow motion, every hull × every element listed once (Butterfly none) |
| `Tools/Build/crystal_morph_harness/` | now also builds and runs the geometry suite (stub extended) |

## 8. Tuning knobs (`Resources/CrystalHullFusionConfig`, per entry)

| Knob | Shipped | What it does |
|---|---|---|
| `peelSeconds` / `flightSeconds` / `mateSeconds` / `dissolveSeconds` | 0.16 / 0.42 / 0.30 / 0.30 | the four beats (1.18 s; generic capture is 0.44) |
| `approachStandoff` / `approachSeconds` | 2.5 / 0.22 | a crystal taken farther than 2.5 hull radii from the hull's centre first flies in WHOLE to that distance (tracking the hull) and peels there (§12) |
| `playbackScale` | 1 | **slow motion for inspection** — 10 to watch faces land one by one; a test refuses it shipped above 1 |
| `peelDistance` | 0.45 | how far faces lift off the crystal, crystal radii |
| `flightBow` | 0.9 | how far out over its patch a face swings before coming down, hull mean half-extents |
| `flightStagger` | 0.45 | nearest-first travelling landing; 0 = all at once |
| `spotConeDegrees` | 12 | cone the contact is searched in |
| `tileFill` | 1.15 | face size vs the gap to its neighbour (1 = just touching) |
| `surfaceLift` | 0.04 | gap to the skin, face radii (anti z-fight) |
| `flareGain` | 2.6 | brightness on landing (hue kept) |
| `arcBoost` / `mateArcDuty` | 2 / 0 | discharge intensity × and silence while mated |
| `sinkDepth` | 0.12 | face radii sunk by the end |
| `convergeToDomainColour` | on | lime pickup → pilot's domain crystal pair over the flight |

## 9. Cost

Measured with the shipped geometry on the real meshes (warm .NET; the Editor's Mono is slower, so
read the ratios):

| | Baked (shipped path) | Missing / stale bake (fallback) |
|---|---|---|
| edit time | `Solve` ~0.1 s per entry, once | — |
| vessel spawn (main) | read the bake's arrays out of its mesh, once per session | capture arrays, a few ms |
| worker | — | `Solve` ~0.1 s, once per pair |
| pickup (main) | ~2 ms: 10.4k start positions, 60×60 Hungarian, a mesh clone | the same, once the worker has landed |
| frame (main) | ~0.25 ms of maths + one 10.4k-vertex upload, for ~1.2 s | the same |

`ProfilerMarker`s: `CrystalHullFusion.Prewarm`, `.Begin`, `.Frame`. If a pickup still hitches,
those three name the culprit; the remaining per-pickup cost is the assignment and the start poses,
and per frame the vertex upload.

A fast "nearest vertices, then their triangles" query was tried for the projection and rejected:
it missed 6–11% of points and landed the rest up to 0.95 patch radii off on the Squirrel's coarse
areas. Solved at edit time, exactness costs nothing anyone waits for.

## 10. Verification status

- **Compiles** against real Unity 6000.0 references, player and editor configs
  (`Tools/Build/unity_refcompile`; the first cut's run was negative-controlled with a planted
  missing member).
- **Runs headless:** `bash Tools/Build/crystal_morph_harness/run.sh` — 47/47 (21 upstream + 26
  fusion, incl. the layout builder, `Solve` through a bind pose, the face anchors, `AnchorMap` and
  the unit-size solve at x0.001 and x1000; a transposed rotation planted in `AnchorMap` and the
  normalisation removed from `Solve` each fail it). Three planted defects each fail it: every template edge marked a bolt, the facing filter
  removed, face normals inverted.
- **Shipped geometry on the real meshes** (scratch driver over the FBX exports): numbers in §1–§3.
- `AssignMinCost` matches brute force on 300 random matrices.
- **Baked in the editor and play-tested working (2026-10-08, `22fba704`).** The editor's bake
  agrees with the offline run on the FBX exports: 60 faces × 31 points, **1,860 of 1,860 points on
  the skin**, template 10,440 vertices, patch radius 0.260 (offline 0.263) - so the headless
  harness's numbers are Unity's numbers. Not yet confirmed: the wing-flap step, MPPM, and a
  Profiler read of `CrystalHullFusion.Begin` / `.Frame`.
- **The fleet (2026-10-08): solved offline, NOT yet baked or played.** All 40 (crystal × hull FBX)
  pairs over the assimp exports — 4 crystals × the 10 hull files the 12 vessels draw — solve with
  **every point on the skin** (table in §12). The static-rig capture, the shader-family handling and
  the animated-crystal pose read are Unity-side and unexercised until the tool runs.

### In-editor verification

0. **Bake first:** **FrogletTools > Vessels > Wiring > Bake Crystal Hull Fusions** → *Bake all*. Expect all
   48 rows CURRENT — Charge `60 × 31`, Mass `60 × 19`, Space `60 × 25`, Time `30 × 25` — each with
   `0 of N off the skin` (or close), and four `<Element>_FusionTemplate.asset` files. Then
   **Validate & Push** in the same window, which commits only the bakes, the templates and the
   config. `CrystalHullFusionBakeTests` should then pass rather than report inconclusive. A row
   reading UNRESOLVABLE names the model importer that still needs Read/Write.
1. Squirrel, skim a **charge** crystal. The frame must NOT hitch; turn on the Profiler and look
   for `CrystalHullFusion.Begin` / `.Frame` if it does. Expect: the crystal's prisms fold into their outer
   pentagons, which lift off and fly to the hull, come down onto it and lie ON it — bent over its
   curves, on top, underside and wings — crackling round their outlines, then sink in. ~1.2 s.
   Domain colour, not lime. Pickup SFX as they land. No husk spray.
2. **If it looks like the old capture, check the console first** for a `[CrystalMorph] [HullFusion]`
   warning — every refusal falls back to exactly the old effect (§0).
3. To study it, set `playbackScale` to 10 on the asset (and back to 1 before committing — a test
   enforces it).
4. Pitch/yaw hard mid-fusion: wing faces stay on the wings.
5. Every element on a skinned hull (Squirrel/Manta/Dolphin), a static hull (Rhino/Urchin/Grizzly)
   and the Serpent: faces land and stay on the skin; on the Rhino, pitch hard - faces on a wing ride
   the wing. **Mass**: the faces must NOT fly off across the sky (that is the shell band unfrozen)
   and must fade at the end. **Space / Time**: faces shrink into the skin at the end (opaque, no
   fade). **Time** mid-wave and **Space** mid-spin: frame 0 of the peel shows each block where it
   WAS, not snapped back to rest. Butterfly: the old capture, unchanged.
6. **FrogletTools > Toolbox > Logging > CrystalMorph** → one `[CrystalMorph] [HullFusion]` line per pickup
   (faces, points, patch radius, domain colour read).
7. Run `CrystalHullFusionGeometryTests` + `CrystalHullFusionConfigTests` (edit mode).

## 11. Follow-ups / known limitations

- **Faces at a wing edge fold onto it.** Laid points past the edge project onto the edge line;
  measured outline-edge stretch ranges 0.06–1.35 (median 0.79). A patch picker that keeps away from
  silhouette edges would fix it.
- **The hull's charge blend shape glides while the faces lie on it** (the level-up lands at
  contact), so faces sit on the pre-glide surface — a few percent of a Squirrel vertex's travel.
- **The face's crackle pattern changes on the peel's first frame** — the subdivided outline's
  segments carry their own seeds, not the crystal's — and frame 0 is otherwise the crystal exactly.
- **One fusion per pickup, no pooling**: a burst of pickups is a burst of 10.4k-vertex meshes.
- **The layout is solved on the hull's BIND pose** (element shapes at zero). A hull whose charge
  shape has grown sits a few percent off the solved skin.
- **Prewarm runs from `VesselAnimation.Initialize`.** Every override calls the base (checked
  2026-10-08: Butterfly, Riptide, Scarab, Sparrow, Urchin), so every vessel prewarms.
- **The baker finds the hull at `Assets/_Prefabs/Spacevessels/<Vessel>.prefab`.** A vessel whose
  prefab lives elsewhere reads UNRESOLVABLE in the window with that path named.
- **Two opt-in mechanisms for crystal retirements now exist** (§3.5 row from the 2026-10-08
  reorient): the omni morph uses a per-vessel container slot
  (`VesselImpactorDataContainerSO.OmniCrystalRetirement`), this uses a Resources table keyed by
  (vessel, element), because elemental collection runs on the skimmer path, which has no such
  slot. Worth unifying once a second hull or element shows which shape generalises.
- **The Scarab's bake is misleading, and so are the Stoat's (2026-10-13).** The Stoat's four entries reuse the
  Squirrel's bakes on the Squirrel model it hides under `StoatHull`, the same shape. The Scarab's is solved on the Sparrow model the Scarab hides at runtime
  (`ScarabHullBuilder` draws a procedural hull), so the window reads CURRENT while the game always
  finds it stale and solves on the procedural body instead — and the stale warning tells the reader
  to re-run the tool, which cannot help. Either bake procedural hulls through
  `IProceduralHullSource.BuildPreviewPieces` (the Butterfly would come with it) or have the tool
  report such hulls as "solved at runtime" and drop their bakes.
- **The bakes are 16 MB of YAML** (`du -sh Assets/_SO_Assets/CrystalHullFusion`): the four shared
  templates are 4 MB, and each of the 48 bakes carries its layout (`PointLocal`, `PointNormalLocal`,
  per point) as YAML vectors, ~240 KB each. Packing the layout into a mesh, as the template already
  is, would cut that by roughly 3x.
- **`FindHullRenderer` is public with one caller, `FindHull`** (`grep -rn "FindHullRenderer(" Assets
  --include=*.cs`). Keep it if a tool needs "the element-shape hull" alone; otherwise make it private.
- **The Butterfly has no fusion.** Its `Hull` MeshFilter is authored empty and filled at runtime;
  a fusion for it would need the solve run on the generated mesh (the runtime fallback could, if
  the generator's output were stable).
- **Space's spin is linear blend shapes**, so a block caught mid-spin is slightly squeezed; the
  anchor frame (centroid, first edge, normal) turns that into a pure rotation + translation. Exact
  for Time's bones.
- **A static hull's patches can land on any part** — a jet, a gun, the Grizzly's projectile mesh.
  If an ability hides a part, faces on it ride the hidden part for the 1.2 s.

## 12. The fleet: every hull × every element (2026-10-08)

### The crystals

Measured with `BuildPanels` on each crystal FBX (assimp export), then confirmed by the full solve:

| Crystal | Drawn by | Faces that fly | Template (verts) | Shader family → what the fusion does |
|---|---|---|---|---|
| Charge | MeshRenderer (edge-arc twin) | 60 pentagons | 10,440 | `_Dull/_BrightCrystalColor` tint, `_opacity` fade, discharge |
| Mass | ONE MeshRenderer, `MassCrystalPrisms.asset` (since 2026-10-12; was 4 nested shells of the FBX) | 60 triangles | 6,120 (FBX; re-measure after the 2026-10-13 re-bake) | `OmniDepthPrismShader`. The fusion forces **`_DepthDriven 0`**: driven, the shader rebuilds each vertex from its plate's rest centre in TEXCOORD2, but the fusion's re-tessellated mesh moves the vertices onto the hull and holds discharge heights in TEXCOORD2 (zero on filler), so a driven or thickness-stretched face lands tens of radii off (measured 36 mesh units on a 1-unit crystal) or NaN. Undriven the vertex stage is the identity, which needs the thickness BAKED into the mesh (`_Thickness 1` on the materials) - `Tools/Build/omni_depth_prism_shader_parity.py` proves both. Fade on `_Opacity`; rim `_BrightColor` converges, `_DarkColor` held. (Before 2026-10-12 the outer Shepard shell flew with its band pinned and three inner shells faded in place.) |
| Space | SkinnedMeshRenderer, blend-shape spin | 60 kites | 8,280 | `SpreadFresnelShader`, OPAQUE: no fade property, so the faces **shrink to their centroids** through the dissolve |
| Time | SkinnedMeshRenderer on a CHILD of the model, 30 bones | 30 rhombi | 4,140 | `SpreadFresnelShader`, as Space |

The earlier notes here ("Space is one connected body", "Time would need the animated pose sampled
first") were both wrong or are now done: Space's deltoidal hexecontahedron is 60 separate kite
prisms, and the animated pose is read (below). Every crystal is ONE face shape, so the solver's
one-landed-grid-per-patch rule held for all four with no change.

**Animated crystals leave from the pose they hold.** The solve records three corners of every face
(`FaceAnchor` / `FaceAnchorRest`). At pickup, only those anchors are skinned — blend-shape deltas
(Space's spin), then bone matrices (Time's flip wave) — exactly as the renderer would, and
`CrystalHullFusionGeometry.AnchorMap` turns each face's three into a rigid map from rest. A block
caught mid-flip peels from mid-flip. A `BakeMesh` + measured-scale version was written first and
discarded: its scale would have been measured off edge lengths that Space's linear blend shapes
shrink mid-spin. The skin needs the crystal mesh readable at runtime (warns once if not).

**First fleet playtest (2026-10-08): Mass "just shrinks to a point", on Squirrel and Dolphin.**
The band freeze never reached the GPU. `Adopt` wrote it into the fusion's property block, and every
`WriteMaterial` began by `GetPropertyBlock`-ing the renderer — whose block was still EMPTY on frame
0 — over it. So the faces rode a live band scaling them by 0–0.33 about the hull's pivot: the whole
fusion collapsing onto the hull's origin. Charge, Space and Time never noticed, because nothing they
need lived only in that seed block (the tint is rewritten every frame). Fixed: the block is the
fusion's own and is never re-read. *A block a component owns must not be round-tripped through the
renderer — the read-back returns what the renderer had, not what you meant.* The same playtest
asked for the outer shell to fly and the other three to fade, which is what ships now.

**Second fleet playtest (2026-10-08): Mass works; Grizzly and Sparrow still read as the old
capture; Urchin and Manta good.** Not static-vs-skinned (Urchin is static, Manta skinned). Measured:
the two failing hulls are the only ones whose near-field skimmer is a 60x `DummySkimmer` — a
collection REACH of 30 units, against 10 for Dolphin and Manta and under 1 for Squirrel. The fusion
peeled where the crystal was taken, so its faces streaked 30 units into the ship in 0.42 s: the
old capture's silhouette exactly. A far-collected crystal now **flies in whole first**
(`approachStandoff` 2.5 hull radii, `approachSeconds` 0.22), to a standoff that keeps pace with the
hull, and peels beside it. The hull's centre and radius are read off the POSED patches through the
pin matrices, so the test is honest for skinned and static hulls at any mesh scale. The
per-pickup `CrystalMorph` line now prints how far out the crystal was taken and whether it flew in.
Serpent (reach 25) and Scarab (15) take the same path. *A reported "it plays the old effect" can be
the new effect seen from too far away.*

**The Manta family's bakes were mostly off the skin.** Their bind-pose mesh is 0.011 units across
(a 100x node scale folded into the bind poses), and the surface query's tolerances are absolute: the
shipped Manta bake landed 115 of 1,860 points, and the same hull shrunk to 0.011 offline landed 3.3%.
`Solve` now normalises the hull to unit size and maps the pins and lengths back (schema 3; every
bake reads stale until re-baked). Offline, the Manta hull at x1, x0.0001 and x1000 now lands 100%.

**Third fleet playtest (2026-10-08, after re-baking): Grizzly, Sparrow and Scarab still not
working; Serpent and Butterfly "don't collect crystals at all".** What was measured, in order:
- *Serpent and Butterfly are not this feature.* The Serpent's near-field skimmer (`VacuumSkimmer`)
  is an INACTIVE GameObject with its SphereCollider disabled and no `SkimmerImpactor`, so the Serpent
  cannot skim-collect a crystal at all; the Butterfly skims with a dust skimmer that acts on lifeform
  hearts only and has no fusion entry. Neither prefab is touched by this branch.
- *Scarab* draws a PROCEDURAL hull (`ScarabHullBuilder`, `IProceduralHullSource`) and switches the
  Sparrow model it was built on OFF at runtime — and the bake-mesh lookup did not ask whether the
  renderer was shown, so its faces landed on the hidden Sparrow skin. The lookup now takes only a
  shown renderer; on the Scarab it falls through to the procedural body and solves at runtime (one
  warning). Its skimmer also runs `ScarabBallForgeBySkimmerCrystalEffect` on every crystal.
- *Grizzly and Sparrow*: the bakes, the hull lookup, the rig's pin count (Sparrow's highest pin 64 of
  65 bones, Grizzly's 7 of 8 parts), the vessel type, the skimmer wiring (both initialise their 60x
  `DummySkimmer`, whose impactor reports to it), the physics layers and every crystal effect on both
  sides were checked and are consistent. **Not yet explained.** Two silent exits now say so: a
  crystal collected by a skimmer with no vessel, and a solution naming a pin the live rig lacks.

**Fourth playtest (2026-10-08): on the Sparrow the Mass inner shells FADE and every crystal
"just disappears"; the console (filtered on `[CrystalMorph]`) showed nothing from this feature.**
The fade is only ever done by the fusion, so `Begin` ran and hid the crystal; the faces were drawn
where nobody could see them. Every world-space size and direction the fusion used was read off the
hull renderer's TRANSFORM - `lossyScale` for the flight bow and the sink, `InverseTransformPoint`
for the pole, `position` for the mesh anchor - and a skinned renderer's transform need not be its
bind space (the Sparrow model carries a node moved 185 units; the Manta family a 100x node scale).
All of them are now read off the POSED hull: the patches through their own pins give the centre,
the radius, a landed face's radius and every patch's direction, in the world. Two more changes:
- a throw anywhere in `Begin` or a frame is an ERROR, once, with its stack, and `Begin` hands the
  crystal back whole to the generic capture instead of leaving it hidden with nothing drawn;
- every line this feature logs is prefixed `[CrystalMorph] [HullFusion]` - they were
  `[CrystalHullFusion]`, so a console filtered on the channel's own tag hid all of them, on every hull.

**Fifth playtest: Sparrow WORKS** (`taken 13.8 from a hull of radius 4.1, flying in 0.22s first` -
the posed-hull sizing was the fix). **Grizzly** logged the new warning: *collected by a skimmer with
no vessel*. The Grizzly carries two skimmers - the 60x `DummySkimmer` its VesselStatus initialises,
and a nested `Skimmer.prefab` at 30x it never does - and the crystal side accepted ANY
`SkimmerImpactor`, so the uninitialised one took the crystal: no vessel, so no fusion, no score
(`OnCrystalCollected` needs the vessel) and no element level. A pre-existing gameplay bug the
fusion's warning surfaced. `ElementalCrystalImpactor.AcceptImpactee` now leaves a crystal to a
skimmer that belongs to a vessel; the Grizzly's DummySkimmer, identical to the Sparrow's, collects it.
*Every earlier Grizzly theory in this section was wrong; the one that held came from a log line
written to name the exit, not from reading code.*

### The hulls

| Vessels | Hull | How it is pinned |
|---|---|---|
| Squirrel, Manta, Termite, Falcon, Shrike, Dolphin, Serpent, Sparrow, Scarab, Stoat | skinned (`FindHullRenderer`) | bones + bind poses, as authored |
| Rhino, Urchin, Grizzly | **static**: a body MeshRenderer + wings / engines / jets / guns / fins as separate MeshRenderers, no skin | `HullRig`: the largest mesh renderer is the BODY and the rig's space; every mesh part under it (in hierarchy order, regardless of active state, so prefab and instance list the same transforms) is a rigid "bone" whose bind pose is the inverse of where it sat against the body when solved. A puppeted Rhino wing carries its patches. |
| Butterfly | runtime-generated mesh | none — no entry |

**At runtime the hull is found by the bake's own mesh first** (`FindHull(…, bakedKey)`): the
skinned renderer or static body whose mesh the bake names, whatever else is drawing under the
vessel at that moment. Only an unbaked entry falls back to "element-shape skin, else largest
skin, else largest mesh renderer". And a pin that is destroyed mid-fusion holds its last pose
instead of ending the fusion (it used to `Destroy` the whole thing). Both came out of the Grizzly
reading "didn't work at all" in the first fleet playtest, cause **not yet confirmed** — the
console's one-time `[CrystalMorph] [HullFusion]` warning names it if it is still there.

The fingerprint grew a part count; the runtime check is the key mesh (skinned mesh or body mesh),
the total vertex count across parts and the part count. The edit-time content hash covers every
part placed in the body's space, so moving a part on the prefab reads stale.

### Offline solve, every pair

Every crystal against every hull FBX the fleet draws (`scratchpad` driver over assimp exports;
the static hulls exported whole, parts placed by the FBX's own node transforms). **Every point of
every face lands on the skin, all 40 pairs:**

| | points per pair | projected | solve (warm .NET) |
|---|---|---|---|
| Charge × 10 hulls | 1,860 | 100% | 21–154 ms |
| Mass × 10 hulls | 1,140 | 100% | 11–23 ms |
| Space × 10 hulls | 1,500 | 100% | 12–38 ms |
| Time × 10 hulls | 750 | 100% | 8–26 ms |

The hulls span a 350× range of model units (Squirrel mean radius 2.1, Rhino 729); the layout is
solved in normalised hull space and comes out the same shape at every scale.

## 13. Status by hull (2026-10-08, after the fifth playtest)

Measured, not assumed: a hull fuses only if (a) its bake resolves and (b) a skimmer its VesselStatus
INITIALISES collects the crystal. (b) is read off each prefab's `_nearFieldSkimmer` and the
`SkimmerImpactor` that reports to it.

| Hull | Fuses | Evidence |
|---|---|---|
| Squirrel, Dolphin, Manta, Urchin, Sparrow, Grizzly | yes | play-tested by the user, all four elements on Squirrel/Dolphin; `HullFusion` log line on Sparrow |
| Rhino | yes, not re-tested since schema 3 | reported fine in the third playtest |
| Scarab | expected yes (runtime-solved), **not re-tested** | its procedural hull has no asset; the bake (on the hidden Sparrow model) always reads stale, and the runtime solves on the procedural body |
| Stoat | **not tested** (entries added 2026-10-13) | the prefab is a text clone of the Squirrel's and still carries its skinned model, hidden at runtime under the procedural `StoatHull`. Its four entries REUSE the Squirrel's bakes (a hull that draws the source's mesh may, `.claude/skills/vessel/SKILL.md`): at edit time the bake reads CURRENT, as the Scarab's does, while the runtime finds that skin hidden and solves on whatever `FindHull` returns, with one stale warning per element. The entries exist because `CrystalHullFusionConfigTests` requires every hull × element (DT-003) |
| Termite, Falcon, Shrike | **no** | `_nearFieldSkimmer` is unset on all three, so no skimmer is ever initialised: crystals are collected with NO vessel - no fusion, and (pre-existing, not this branch) no score or element level. Their entries stay in the config for the day the skimmer is wired. |
| Serpent | **no** | its only skimmer (`VacuumSkimmer`) is inactive, collider disabled, no impactor - it does not collect crystals at all (pre-existing) |
| Butterfly | no entry | hull generated at runtime. Collects (generic capture) only since 2026-10-09: its one skimmer, the dust capsule, is off in Mass mode, so it took no elemental crystal until the always-on far-field crystal catcher landed (`BUTTERFLY.md §3.1a`) |

