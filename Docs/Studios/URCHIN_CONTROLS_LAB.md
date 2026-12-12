# Urchin controls lab

**Live page:** https://claude.ai/artifact/N1hBK9ahHdG2nVGPZLYGtX (private to Garrett until shared) ·
**Source:** `Docs/Studios/UrchinControlsLab.html` (the repo copy is the source; republish to the same URL) ·
**Kind:** browser studio (three.js r128) + headless scorecard + shared decision log (`decisions`).

**The decision it exists to make:** how the reworked Urchin (`rw-urchin-1xe8jv`, built in PR 2735, never flown before
it reached bleeding-edge) should aim and orbit on a rail. Garrett flew bleeding-edge on 2026-12-11/12 and reported the
controls "did not work well". The lab ports the shipped rail model line for line and sets four alternatives beside it.

## Round 2 (2026-12-12, branch `claude/urchin-controls-lab`)

**Garrett's decisions applied** (decision log, round 1): rail scheme = **Same as flying**. Round 2 opens on it. The
request: "make it a little easier to roll over the edge and around a curve in a 1D prismscape", and "fill the artifact
with 2D and 3D prismscapes so we can learn the rules and ensure that the environment respects them". Garrett added
mid-round: gyroid, Borromean and Schwarz-P are 2D; quasicrystal and nested gyroid are 3D.

### What was built

- **Three assists for Same as flying**, each a lab knob (Rail tab) with 0 = the game today. The **Round 2 proposal**
  button turns on carry 1, carve and round corners:
  - **Curve carry** (`curveCarry`): each frame the hull is turned by the rail's own turn since the last frame (parallel
    transport). Bends and the helix's twist swing your nose and up with them; the stick only adds to that.
  - **Edge roll** (`edgeMode`):
    - **Carve** (1): steer across the rail while moving and you roll round it toward where you point. Strongest at
      22 deg off the rail, none along it, none past 45 deg, so wide aims never carve.
    - **Lean** (2): while you look along the rail (within 35 deg), stick sideways rolls you round it and turns the nose
      a quarter as much.
    - Rate: `edgeRollRate` 120 deg/s, the rework's `railRollRate`.
  - **Round the corners** (`cornerRound`): rides a rounded box instead of the exact box support.
- **The ride height is now the game's** (`GVT.RideSurfaceOffset`): the prism's box support (1.5 u out on a face, 2.12 u
  over an edge) plus `rideSurfaceClearance` 1.5. Round 1 used a constant 3 u.
- **Prismscapes** (new drill *Rules: prismscape garden*; also in Free ride; header *Go to*), ported from bleeding-edge:
  - `PrismscapeTopology.DimensionOf`, line for line, on an index of every scape prism (`QuerySphere`, self counted).
  - `GunVesselTransformer.TryBeginRide`: 0D refused, 1D rail in laid order, 2D/3D marble.
  - `BlockscapeFollower`: authored +Z normal, hover spring, marble inertia, rim wrap, nearest-prism ground refresh, and
    the layered climb with stack eligibility. Code defaults; the prefab serializes only 300 / 20 u/s.
  - All in a new Surface tab, with the census constants and a **flora element** switch (0 Time/Charge, 1 Mass, 2 Space).
- **The scapes**: five flora at the game's sizes per element, plus declared containers and two planted defects.

  | Scape | How the game knows | Built from |
  |---|---|---|
  | Gyroid flora | census | TPMS gyroid, period 120 x LatticeScale, NN 7.79 x LS, LeafSize per element |
  | Schwarz-P flora | census | TPMS P, period 60 x LS, NN 5.45 x LS |
  | Borromean flora | census | three-disc stand-in at the fitted plate size and spacing (`BorromeanSurfaceData`) |
  | Quasicrystal flora | census | icosahedral cut-and-project, one strut per edge, edge 24 x LS (ball window 1.4: NN 0.526 edges, as in the game) |
  | Nested gyroid flora | `ILayeredPrismscape` | 7 sheets G = -1.2..1.2, period 240 x LS, struts along the gradient (odd stack) |
  | Spawnable gyroid | Trail declares 2D | `SpawnableGyroid.cs:77` (sizes: the Time gyroid flora's) |
  | Cell environment block | Trail declares 3D | `CellEnvironmentSpawnableBase.cs:209` |
  | Ruins | a Trail of one per prism | `SkeinController.Ruins.cs` |
  | Flat wall | Trail declares 2D | a wall |
  | *Planted: wall in a default Trail* | `new Trail()` = 1D | must FAIL (kernel) |
  | *Planted: gyroid with Z in the surface* | census | must FAIL (normals) |

- **Prismscapes tab**: the rules each column checks, an element matrix, and a row per scape. The columns are:
  - **reads as**: the dimension histogram, which must be 90 % the design's.
  - **kernel**: every prism must start the ride the design calls for.
  - **normals**: 95 % of +Z within 25 deg of the true normal.
  - **reach**: every prism has a neighbour within ground reach, and the scape is one island.
  - **stack**: sheet +Z points up the stack, and the next sheet is in reach.
  - **ride**: a scripted 6 s marble ride that is never out of reach, with hover error under 1.5 u over the sheet.
    Layered scapes must climb.

Sizes came from a read of the flora assets and assemblers (element LeafSize/LatticeScale in
`Assets/_SO_Assets/Lifeforms/<X> Flora <El>.asset`; spacings measured on the game's own tables). The lab's sampler was
calibrated to them: gyroid census 30 vs the game's ~31, Schwarz-P 18 vs ~22, quasicrystal Mass 12 vs 12 and Time 336 vs
~390.

### Scorecard (rails, `runBatch()`, seeds 1-3; new columns in bold)

| Scheme | Thumb load | Ahead held % | **Bend hands-off %** | **Over edge s** | **To underside s** | **Edge bump u** | Aim s | Aim s rookie | Reversals |
|---|---|---|---|---|---|---|---|---|---|
| Shipped (as built) | 1.00 | 100 | 0 | 0.8 | 1.5 | 0.62 | 0.2 | 4.2 | 0 |
| Hold aim | 0 | 100 | 100 | 0.7 | 1.5 | 0.62 | 0.7 | 1.0 | 0 |
| Same as flying (game today) | 0.81 | 100 | 0 | 5 (cannot) | 5 (cannot) | 0.09 | 0.9 | 4.8 | 7 |
| + curve carry | 0.01 | 100 | **100** | 5 | 5 | 0.09 | 0.9 | 4.8 | 3 |
| **+ carry + carve + round corners** (the proposal) | 0.04 | 100 | **100** | **0.9** | **1.6** | 0.08 | 1.3 | 4.8 | 3 |
| + carry + lean + round corners | 0.05 | 100 | 100 | 1.0 | 3.2 | 0.08 | 1.0 | 4.3 | 5 |

Over edge / to underside = seconds to orbit the rail 90 / 180 deg and hold it 0.3 s while riding with RT. Edge bump =
how far the ride height rises and falls on the way round. The other round 1 columns are unchanged.

### Prismscapes: the element matrix (flora, `elementMatrix()`)

| Flora | Design | Time / Charge | Mass | Space |
|---|---|---|---|---|
| Gyroid | 2D | 2D 100 % PASS | **0D 65 %**, 2D 35 % FAIL | 2D 56 %, **3D 44 %** FAIL (reads) |
| Schwarz-P | 2D | 2D 100 % PASS | **0D 100 % FAIL (refused)** | 2D 100 % PASS |
| Borromean | 2D | 2D 100 % PASS | **0D 100 % FAIL (refused)** | 2D 100 % PASS |
| Quasicrystal | 3D | 3D 100 % PASS* | **2D 100 %** FAIL (reads) | 3D 100 % PASS* |
| Nested gyroid | 3D | 3D PASS (climbs) | 3D FAIL (reach: 52 islands) | 3D PASS |

\*The quasicrystal's ride is not counted. It is a volume of thin struts, the marble's floor is each strut's +Z, and the
game poses a strut only by its bond (+X); how it is rolled about the bond was not read.

The other scapes (flora at Time):

| Scape | Result |
|---|---|
| Ruins | 0D, refused: PASS |
| Cell block | 3D: PASS |
| Planted default-Trail wall | slides as a RAIL with 66 u hops: **FAIL, as planted** |
| Planted bad normals | 0 % on the normal: **FAIL, as planted** |
| Flat wall and spawnable gyroid | **FAIL on the ride**: see finding 5 |

### Found

1. **On one thumb, Same as flying cannot get over the edge.** `RideSurfaceOffset` puts you on the face your up points
   at, and the two-stick path changes that face with roll. The one-thumb sphere has no roll. Carve or lean fixes it
   (0.9 s to the side face).
2. **Every bend is steered by hand.** Thumb load is 0.81 on a 200 u bend. Curve carry makes it 0.01: hands-off, the nose
   stays ahead 100 % of the time (0 % today).
3. **Carve vs lean.** Carve reaches the underside in 1.6 s but slows a skilled 40 deg aim from 0.9 s to 1.3 s. Lean
   leaves aim at 1.0 s but takes 3.2 s to reach the underside. The proposal picks carve.
4. **Mass flora are mostly unrideable.** Flora carry no Trail (`Prism.Initialize` nulls it), so the census decides. At
   Mass sizes the census radius (3 x the largest LeafSize) is shorter than the spacing:
   - Schwarz-P: 9.1 u radius against 14.7 u spacing.
   - Borromean: 9.0 u against 11.8 u.

   Every prism reads 0D and the Urchin is refused. The Mass gyroid reads 0D on two prisms in three.
5. **The marble flies off your own surfaces.** Rim wrap turns the floor at `normalTrackingRate` 5/s:
   - At the flora's 20 u/s it holds a sheet.
   - At 60 u/s a flat wall is out of reach 21 % of the time.
   - At your own surfaces' 300 u/s, 93 %.

   Normal and hover tracking at 40/s hold it even at 300.
6. **Two species read the wrong dimension at some elements.** These ride the same marble, so the ride is unaffected;
   anything else that reads the dimension sees the wrong one.
   - Quasicrystal at Mass reads 2D: a 42 u census radius on a 46 u lattice.
   - A Space gyroid colony reads 3D on 44 %: a 120 u radius on a 25 u spacing.
7. **The Mass nested gyroid has gaps the marble cannot cross.** Its sheet spacing (~33 u) is wider than the ground reach
   (2.5 x 11.5 + 2 = 31 u), so the copy breaks into 52 islands. This is uncertain: the game fits plate clearance and may
   shrink plates further.

### Checked

- `verify_lab.cjs` PASS (desktop and phone, no console errors, deterministic batch). It ran on a copy with three.js
  routed locally.
- `runBatch()` and `elementMatrix()` run headless (0.3 s and 0.9 s). Both planted scapes read FAIL, and the rail
  planted row still reads mirror YES. Parked drift is 0 for every scheme.
- Screenshots read: a carve on the long straight, rolling the Time gyroid (ground prism and normal drawn), the nested
  gyroid, and the Space quasicrystal.
- Not checked: a real gamepad, and the game itself. The Mass and Space flora findings are census arithmetic on copies
  at the game's sizes, not counts from a running cell.

### What the lab does NOT model (round 2 additions)

- The flora are copies at the game's sizes and spacings, not its tilings. The Borromean membrane is a three-disc
  stand-in.
- Rail prisms are not in the spatial index, so a marble cannot hop from a surface onto a rail.
- There is no surface payoff: no grow, restore or steal.
- A single flora plant alone is not modelled (the census on one plant is lower than on a colony patch).

### Decision needed (designer)

1. **Edge roll:** carve, lean, or neither.
2. **Curve carry:** on, and at what share.
3. **Round corners:** yes or no.
4. **Mass flora:** what should a Mass flora read as? Options:
   - Fix the plates or the spacing.
   - Declare the dimension on the plant, the way `ILayeredPrismscape` declares the nested gyroid.
   - Scale the census radius to spacing rather than leaf.
5. **Own-surface speed:** should 300 u/s keep a sheet, by faster tracking or a speed cap on surfaces?

Record each choice in the Decisions tab. Nothing in the game changes until then.

## Round 1 (2026-12-12, branch `claude/urchin-controls-lab`)

### What was built

- The shipped one-thumb sphere, ported from `GunVesselTransformer` on bleeding-edge `958b436`: free flight
  (`Pitch` / `Yaw` with no roll, throttle `RT - LT`, `DefaultMinimumSpeed 0`), the latch seed (`SeedTrailRide`), the
  grind (`Slide`, `TrailFollower.RideTheTrail`: inertia 6, tracking 5, own 300 / rival 20 u/s x 0.75), the rail aim
  (`RailAim`), the re-face rule (`UpdateRailFacing`), the end launch (x1.2, grace 0.35 s, bleed 36 u/s) and the
  no-lag nose with its 135 deg/s catch-up cap (`NoLagFraction`). Stick curve: `BaseInputStrategy.Ease(2x)`.
- Five rail schemes, switchable live (header or Controls tab). Off a rail every scheme flies the shipped sphere.

  | # | Scheme | Stick on a rail | Status |
  |---|---|---|---|
  | 0 | **Shipped (as built)** | x rolls round the rail (about the trail's index axis); y is an absolute point on the 180 deg arc, centre = side | the game today |
  | 1 | **Hold aim** | same arc, but y moves the aim at a rate and it stays; latch looking ahead; aim past the side with no trigger = forward swaps | proposal |
  | 2 | **Look ahead, aim on X** | nose always ahead; hold X and y sweeps the aim; release fires Snipe and the nose returns; flick down (no trigger) turns round | proposal |
  | 3 | **Twin-stick aim** | left x rolls, flick down turns round; right stick looks (135 deg sideways, 60 up), springs back | proposal (not one-thumb on a rail) |
  | 4 | **Same as flying** | pitch and yaw as in open space; the rail carries you; forward flips past broadside (0.35 hysteresis) | proposal (the pre-rework ride on one thumb) |

- Drills by the element rule (`/labmaker` 1.5): **Time** rail race (rings threaded by riding and by aimed exits),
  **Space** Snipe crystals from the ring rail (60 s), **Mass** ride your own wake and Make Trail (60 s).
  **Charge (dogfight) is not built**: Burst has no aim, so it tests nothing about these controls.
- Gamepad (the game's mapping, Y negated), the game's keyboard keys plus E/C/R extras, touch sticks and buttons.
- `window.__lab` (alias `__urchinLab`) with the manual clock, seeded `reset`, `score`, `state`, `runBatch`.

### Scorecard (round 1, measured with `runBatch()` at shipped numbers, seeds 1-3)

| Scheme | Look-ahead % | Latch swing deg | Thumb load | Ahead held % | Aim s skilled | Aim s rookie | Reversals | Roll mirrored | Exit error deg | Parked drift u |
|---|---|---|---|---|---|---|---|---|---|---|
| Shipped (as built) | 0 | 63.5 | 1.00 | 100 | 0.2 | 4.2 | 0 | **YES** | 80.6 | 0 |
| Shipped, linear stick | 0 | 63.5 | 1.00 | 100 | 0.2 | 4.2 | 0 | **YES** | 80.6 | 0 |
| Hold aim | 100 | 24.2 | 0 | 100 | 0.7 | 1.0 | 0 | no | 0 | 0 |
| Look ahead, aim on X | 100 | 24.2 | 0 | 100 | 0.7 | 1.0 | 0 | no | 0 | 0 |
| Twin-stick aim | 100 | 24.2 | 0 | 100 | 0.6 | 3.3 | 0 | no | 0 | 0 |
| Same as flying | 66.7 | 0 | 0.81 | 100 | 0.9 | 4.8 | 3 | no roll | 10 | 0 |
| *Planted: Hold aim rolling about the index axis* | 100 | 24.2 | 0 | 100 | 0.7 | 1.0 | 0 | **YES** | 0 | 0 |

Columns: look-ahead = % of a hands-off ride (RT held) with the nose within 30 deg of travel; latch swing = nose swing in
the first 0.5 s after latching; thumb load = mean stick a skilled pilot needs to keep the nose ahead round a 200 u bend;
aim = seconds to put the nose on a direction 40/70/110/135 deg off the rail and hold it 0.3 s (5 = never; rookie = 0.2 s
reaction + 0.15 wobble); reversals = ride reversals while a trigger was held; roll mirrored = stick right orbits the
other way when riding against the trail's laid order; exit error = angle between the flight after running off a rail
and the rail's exit line. The latch swing of 24 deg in schemes 1-3 is the seeded 10-40 deg dive the pilot latched with.

### Found (hypotheses from the code, each measured by a column; fly them to confirm)

1. **Centre stick looks sideways on a rail** (look-ahead 0 %, thumb load 1.0). `RailAim` maps stick y to an absolute
   angle; at rest the nose and camera look straight out from the rail, so a hands-off ride is watched side-on and
   seeing ahead means holding the stick fully up the whole ride.
2. **Latching swings the camera** (63.5 deg in 0.5 s, toward 90). `SeedTrailRide` resets chirality to 1; the next
   `RailAim` targets the side pose.
3. **Running off the end throws you sideways** (exit error 80.6 deg). The launch hands free flight 1.2 x the grind speed
   and free flight flies the nose, which is side-on.
4. **Roll is mirrored on half the rails.** `RailAim` rolls about `RibbonAxis()` (index order), not the way you face.
   Your own wake ridden back is always ridden against its index order. The planted control row proves the column sees it.
5. **Half stick barely moves an absolute aim** (`Ease(2x)`: half stick = 29 % = 26 deg of arc). The skilled column
   cannot show it (the pilot inverts the curve); the rookie column shows any wobble is aim error on an absolute map.
6. **Neither trigger = full stop in open space** (`DefaultMinimumSpeed 0`). Felt, not scored; Flight > Idle cruise tries a fix.
7. **Doc vs code keys:** `URCHIN_REWORK.md` says W = forward and R = Make Trail; `KeyboardInputStrategy` has W/S as
   pitch, Right Shift as forward and T for Make Trail.

**Same as flying** shows the old trade: no swing and no mirror, but the pilot steers every bend (load 0.81) and looking
past broadside reverses the ride (3 reversals).

### Checked

- `node .claude/skills/labmaker/verify_lab.cjs` PASS (desktop 1600x900 and phone; no console errors; hooks; SPEC in
  range; manual clock; deterministic batch across two loads), run on a copy with three.js routed to a local r128
  (the CDN is not reachable from the build container). Screenshots read: desktop, phone, and a 4 s ride of schemes 0 and 1.
- Drills driven headless: the ring rail latches at 0.6 s in Snipe; the race's straight flows into the sweeper; Make
  Trail is laid and ridden in the Mass drill.
- Parked drift is 0 for every scheme (the control). The planted defect reads "YES".
- Not checked: a real gamepad in the claude.ai viewer (the Gamepad API may be blocked there; open the repo file in Chrome).

### What the lab does NOT model

Colliders (latching is a 4.5 u distance test), the Catmull-Rom spline and hole bridging, the 2D surface ride, prism
growth and stealing, Mend, Lime Sense, Turncoat, the energy volley, boost, drift, impacts, `StepTowardTarget` (a lab
exponential chase), `CameraManager` (a chase camera from `UrchinCameraSettingsSO`'s offset), the game's AIPilot (the
scorecard's pilots are the lab's), and the real courses (Skein, Regatta, Brood Rush).

### Decision needed (designer)

Which rail scheme, or which mix (for example Hold aim's rate stick with Look ahead's return-to-ahead), and whether open
space should cruise with no trigger. Record it in the page's Decisions tab; the next round reads the log first. Nothing
in the game changes until then: a pick graduates to `GunVesselTransformer` with an edit-mode test per column
(`/labmaker` 7).
