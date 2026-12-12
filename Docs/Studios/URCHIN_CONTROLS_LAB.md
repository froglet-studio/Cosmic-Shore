# Urchin controls lab

**Live page:** https://claude.ai/artifact/N1hBK9ahHdG2nVGPZLYGtX (private to Garrett until shared) ·
**Source:** `Docs/Studios/UrchinControlsLab.html` (the repo copy is the source; republish to the same URL) ·
**Kind:** browser studio (three.js r128) + headless scorecard + shared decision log (`decisions`).

**The decision it exists to make:** how the reworked Urchin (`rw-urchin-1xe8jv`, built in PR 2735, never flown before
it reached bleeding-edge) should aim and orbit on a rail. Garrett flew bleeding-edge on 2026-12-11/12 and reported the
controls "did not work well". The lab ports the shipped rail model line for line and sets four alternatives beside it.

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
