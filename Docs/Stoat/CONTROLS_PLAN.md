# Stoat controls: fly with one thumb, aim the black hole with the other (plan)

**Status:** confirmed by Yash on 2026-12-10 and being built (section 14 holds his decisions; where a decision differs
from the text above it, the decision wins). The artifact: https://claude.ai/artifact/2owGsFmF8gqQB3FbmFHURu (the right
stick moves a wireframe black hole, the right trigger places it, the swing flies round it).

**Yash's spec (2026-12-09):**
- **Left thumbstick:** flies the Stoat as a one-thumb flyer.
- **Right thumbstick:** moves a NEW wireframe black-hole reticle around the space ahead. The wireframe shows the hole
  that will be placed: the bent space-time and an arrow along the curved path, like today's reticle and arrow.
- **Right trigger:** places the black hole where the reticle is.

**This deliberately replaces what PR #2565 marked final** (the trigger picks the turn, the hole per trigger, the swing
reticle, settled by Yash and Caleb on 2026-12-04). Yash asked for the change, so this doc treats the new scheme as the
design. What carries over unchanged is listed in section 6; what is removed is section 7.

**Read with:** `Assets/_Scripts/Controller/Vessel/R_VesselActions/STOAT.md` (the swing as built),
`STOAT_DIPOLE.md` §1b-§1e (its mechanics), `Docs/Stoat/MASS_PLAN.md` and `MASS_L5_PLAN.md` (PRs #2645, #2646: holes
swallow prisms and leave a shielded stone), `Docs/Reports/STOAT_STATUS_2026-12-01.md`. The sibling plan for the left
trigger's neck-latch hunt and Charge L5 is in flight in another session: this plan leaves **LT free for it** and binds
nothing to LT.

---

## 1. What exists today (bleeding-edge c45aa945d2)

| Piece | Where | What happens to it |
|---|---|---|
| Two-thumb flight: yaw / pitch / roll from both sticks' mix (`XSum`, `YSum`, `YDiff`) | `Stoat.prefab` uses the base `VesselTransformer` | **Replaced** by one-thumb flight (section 2) |
| One trigger, one lone hole `loneAhead` 100 u ahead, `loneSide` 20 u to the pressed side | `StoatSlingExecutor.LaySwing`, `StoatSlingMath.SwingHole` | **Replaced**: the hole goes where the reticle is |
| LT + RT within 0.1 s = the pair (`swingAhead` 120 / `swingSide` 60) | `StoatSlingMath.PairPress` | **Removed** from the triggers (section 7, Q3) |
| The other trigger mid-swing = a swimming stroke | `StoatSlingMath.Strokes`, `StrokeHole` | **Becomes** "place again mid-swing" (section 4.3) |
| The squeeze sets the turn (15° .. 180°), release lets go | `SwingTriggerDegrees`, `holdRampSeconds` | **Kept** on RT (section 4) |
| The swing itself: catch when level (90°), ω = v / d ≤ 180°/s, eased (0.2 s), `HoldCircle`, warp, momentum, fling | `StoatSlingMath.SwingStep`, `EaseTurn`, `HoldCircle`, the executor | **Kept**, unchanged |
| Swing reticle design E (faded lattice, path, exit arrow, fan) for the local pilot only | `StoatSwingReticle`, `StoatSwingReticlePass`, `StoatSwingReticleConfig.asset` | **Extended**: the same drawing, shown BEFORE the hole exists, at the aim point (section 3.3) |
| The forecast flies the executor's loop forward from any two hole positions | `StoatSlingMath.PredictSwing(position, forward, up, turnRate, steerRate, holeA, ...)` | **Reused as is**: the aim point is passed as `holeA` |
| Flick turn and swing steer read both sticks' travel | `StoatSlingMath.StickTravel`, `AimGain` | **Left stick only** (the right stick aims now) |
| Steering at speed (`SteerScale`) | `StoatPathfinderExecutor` → `ExternalTurnRateMultiplier` | **Kept** |
| X = hold still (Sparrow stance), `StoatHoldAction` | `Button1Action` | **Kept** |
| Press / release replicate per side; every peer lays its own copy from the pose at the press | `StoatSlingActionSO`, the executor | **Changed**: the press carries the aim point (section 8) |
| The autopilot presses a side toward the turn it wants | `StoatSlingExecutor.AutopilotSwing` | **Changed**: it picks an aim point (section 9) |

The fleet's one-thumb hulls (Sparrow, Serpent, Grizzly, Termite, Falcon, Shrike, Honeyguide) all fly on
`SingleStickVesselTransformer`: pitch from left y, yaw from left x, and a bank into the turn from left x (no roll
the pilot decouples). Setting it sets `VesselStatus.IsSingleStickControls`, which every input strategy already reads:
- **Touch:** `TouchInputStrategy.SingleStickHull`, so the right thumb no longer mirrors the left; the AIM touch region
  (`FlightTouchClaims.IsAimRegion`, `ApplyAimTouch`) writes `RightNormalizedJoystickPosition` from a drag. That is the
  reticle's touch input, already built.
- **Desktop:** `InputController.UseSingleStickMouse` switches to `SingleStickMouseInputStrategy` (mouse is the flight
  stick, WASD adds to it, LMB / Right Shift is the right trigger side, RMB / Left Shift the left).
- **AI:** `AIPilot` has its `IsSingleStickControls` branches (roll from x, no boost decouple).

So one-thumb flight is a prefab swap, not new flight code.

## 2. One-thumb flight (left stick)

- `Stoat.prefab`: the base `VesselTransformer` becomes `SingleStickVesselTransformer`, with the Stoat's current
  `DefaultThrottleScaler` 48, its pitch / yaw scalers and `RotationThrottleScaler` carried across. Speed is not on the
  stick: the Stoat cruises, and its speed comes from the swing (warp, momentum, fling) exactly as now.
- Up / down on the stick pitches, left / right yaws and banks into the turn, as on the Sparrow. Invert-Y follows the
  player's existing flight setting (no new setting).
- `StoatAnimation` already reads `EasedLeftJoystickPosition` for the spine bend and head turn; on a single-stick hull
  `VesselAnimation` puppets from the left stick alone. No change.
- **Flick turn** (`flickTurnMax` 2, `flickTravelRate` 5, `flickEaseSeconds` 0.15) reads the LEFT stick's travel only.
  If it read the right stick too, aiming the reticle would make the hull turn harder.
- **Swing steer** (`swingSteerGain` 2) and **steering at speed** (`steerSteadiness` 1, `steerFloor` 0.3) are kept, on
  the left stick.
- `StoatPathfinderExecutor.StickSteerRate` (the forecast's steer) must use the single-stick transformer's rates
  (left x, left y, the bank), not `XSum` / `YSum` / `YDiff`. It asks the transformer, so the cleanest form is a
  `VesselTransformer.StickTurnRate()` the base and `SingleStickVesselTransformer` each answer.

## 3. The reticle (right stick)

### 3.1 Where it lives

The reticle is a point **in front of the hull, moving with it**, on an **aim plane** `aimAhead` units along the hull's
nose and square to the CAMERA's view. The stick's position (not its speed) sets where on that plane:

```
centre  = hull.position + hull.forward × aimAhead × reach
offset  = (camera.right × s.x + camera.up × s.y) × aimSideMax × reach      s = the eased right stick, clamped to the unit disc
aim     = centre + offset, then pushed out to at least aimMinSide × reach from the nose line (3.2)
reach   = Space's orbitReach (×1 → ×1.4 at Space 10): the reticle's range grows with the swing's reach
```

- **Camera-relative, so up on the stick is up on the screen.** The chase camera (`StoatCameraSettingsSO`, follow
  offset (0, 6.5, -21)) sits behind and above, so the camera's right and up are close to the hull's; using the
  camera's axes keeps the reticle where the thumb expects even while the hull is banked into a turn. The aim plane's
  DEPTH is along the hull's nose, so the hole is always laid ahead of the Stoat, never behind the camera's view of it.
- **Position, not rate.** Let go of the stick and the reticle eases back to the rest point in `aimReturnSeconds`.
  A rate reticle (the stick pushes it, it stays where left) was considered: it fights the hull's own turning, because a
  parked reticle in the hull's frame swings across the world every time you turn. Position mode reads at a glance:
  the thumb's place is the hole's place. Q1 offers the alternative.
- **Eased** over `aimEaseSeconds` (0.08 s), so a twitch does not throw the wireframe.

### 3.2 The rest point, and why a hole is never on the nose

A hole on the nose line catches you head-on: the swing starts when the hole is level with you (`swingCatchDegrees`
90°), and a hole dead ahead is never level until you are through it (ω = v / d with d near 0). #2533 tried the nose line
on 2026-12-02 and it was dropped the next day. So:
- **The stick at rest shows the reticle at the last side it was pushed to,** `aimMinSide` (20 u, today's `loneSide`)
  off the nose line. Before any push it rests to the right (RT's side today).
- Any aim closer to the nose line than `aimMinSide` is pushed out to it, along the stick's direction.
- So a short tap of the stick toward a side, then RT, is today's lone turn hole (100 u ahead, 20 u aside). A full push
  is a wide, gentle swing (60 u aside, today's pair spacing).

### 3.3 What is drawn: the wireframe hole before it exists

Today's design E (`StoatSwingReticle`), drawn at the aim point while nothing is placed, for the local human pilot only
(`IsLocalHumanPilot`, unchanged):
- **The bent space-time:** the two pinched lattice discs, faded (`latticeAlpha` 0.2 / 0.085), centred on the aim point
  and pinched toward it; as now, brightest where the path passes nearest.
- **The horizon:** a thin wireframe sphere at `swingHorizon` 0.8 u, scaled up to read at range (`aimHorizonScale`).
- **The curved path and arrow:** `StoatSlingMath.PredictSwing` from the hull's pose with the aim point as `holeA`, the
  current RT squeeze as its turn (or `aimForecastSqueeze` when RT is not touched), and the left stick's steer rate. The
  path, the exit ray and the arrowhead are today's. If the forecast never reaches the swing (out of reach, behind), the
  path is drawn dim to `aimFailAlpha` and ends in no arrow: the pilot sees the hole would not catch.
- **The fan:** today's exit fan while the RT squeeze moves, unchanged.
- **Unplaced vs placed:** the unplaced wireframe draws at `aimAlpha` (0.55) of the placed hole's alpha. On RT the
  wireframe snaps to full and stays on the placed hole (world-fixed); the reticle for the NEXT hole appears again at
  the aim point once `swingLayCooldown` allows another.
- Every line in the pilot's domain signal colour from the worn colour set, through `StoatSwingReticlePass`, after the
  black-hole lens (unchanged). No colour literal.

## 4. The trigger flow (aim, place, swing)

### 4.1 One hole

| Step | Input | What happens |
|---|---|---|
| **Aim** | right stick | the wireframe moves; the path and arrow show the swing from here |
| **Place** | RT press edge | a black hole is laid at the aim point (world-fixed from now). `swingLayCooldown` (Charge: 0.3 s → 0.1 s at Charge 10) gates it, as now |
| **Turn amount** | RT squeeze, read every frame | 15° (a touch) .. 180° (all the way), today's `SwingTriggerDegrees`, unchanged |
| **Swing** | fly past | within `swingReach` × Space and once the hole is level (90°), the swing turns you round it (ω = v / d ≤ 180°/s, eased), warps your clock, and lets you go when you have turned the squeeze's angle; keeps the warp as momentum |
| **Let go early** | RT release mid-swing | leave at once, as now |
| **Collapse** | RT released and not swinging | the hole collapses `swingReleaseSeconds` 0.35 s later; held, it stays until passed or `swingSeconds` 4 s. The collapse throws the Charge ripple and (MASS_PLAN) leaves the stone |

### 4.2 The left stick during the swing

The left stick flies, and while a hole swings you it steers at `swingSteerGain` × to lift the swing out of its plane,
as today. The forecast and arrow follow it live.

### 4.3 Placing again mid-swing (the swim, one-handed)

Today's swimming stroke needs the OTHER trigger. With one trigger, the stroke is **RT released and pressed again while
a hole swings you**: the new hole goes where the reticle is (not a mirror), and `swimRule` (Both pull, shipped) decides
what the old hole does. The reticle shows where the next stroke will catch, so the pilot chooses the stroke's side and
depth instead of the mirror rule. `StrokeHole`'s mirror becomes the AI's choice only (section 9). Q4.

### 4.4 The release-press gap

RT released then pressed within the hole's 0.35 s collapse window: the new press places a NEW hole and the old one
finishes collapsing (one live hole plus one collapsing, at most two). No hole is "moved". The pair's lean, balance and
straightening only apply when two holes are up at once, which this allows only under Both pull.

## 5. The input map

| Device | Fly (one thumb) | Aim the reticle | Place / turn amount | Hold still | LT |
|---|---|---|---|---|---|
| **Gamepad** | left stick | right stick | RT press places; RT squeeze = turn (analog) | X (`Button1Action`) | left free for the latch hunt (sibling plan) |
| **Keyboard + mouse** | WASD (digital, `KeyboardStick`) | mouse: the virtual stick (`MouseVirtualStick`, spring at centre, hold annulus at the rim) moves the reticle | LMB press places; held longer ramps the squeeze over `holdRampSeconds` 1 s (no analog) | Space (`Button1Action` on the one-thumb mouse map) | RMB / Left Shift left free |
| **Touch** | the left flight thumb (single-stick hull) | the right AIM region: drag from where the thumb lands (`ApplyAimTouch`, `RightNormalizedJoystickPosition`) | lifting the aim thumb places; how long it was held ramps the squeeze | the existing on-screen X | free |

Notes:
- **Keyboard + mouse is the one real change to an input strategy.** On every other one-thumb hull the mouse is the
  flight stick. On the Stoat the mouse must aim (it is far better at a point than WASD is), so the Stoat needs a
  per-hull switch: `SingleStickMouseInputStrategy` routes the mouse's virtual stick to the RIGHT stick and WASD alone to
  the left when the hull asks for it (a flag on the vessel, e.g. `VesselStatus.AimsWithRightStick`, set by the Stoat's
  executor, read live like `IsSingleStickControls`). Q2: or keep the mouse on flight and aim with IJKL.
- **Touch: lift to place** is the slingshot gesture (drag out, let go). A tap without a drag places at the rest point.
  Dragging back inside the dead zone and lifting cancels. Q5.
- **The four-icon row's control chips** come from `InputHintBindingMap`; the Space ability's chip changes from
  "LT / RT" to "RT", and a right-stick "aim" hint is added to the Stoat's control hints.

## 6. What stays exactly as it is

The swing's maths and feel (catch at 90°, ω = v / d ≤ 180°/s, `swingEaseSeconds`, `HoldCircle`, `Settled`), the warp
and momentum (Time), the Chain (Time 5), Heavy Hole (Mass), the Charge ripple and Siphon, Accretion (Space 5), the
cooldown as Charge's spawn rate, `holdRampSeconds`, the 20 % slower cruise, steering at speed, swing steer, X stance,
"an owned hole moves no vessel", the reticle's look numbers, and the drawing being local to the human pilot.

**The Mass plans fit unchanged.** A placed hole is the same `BlackHole` sink through `BlackHoleRegistry.Spawn`, owned by
the Stoat, with the same `holePull` weight read at the press and the same death in `EndSwing`. So MASS_PLAN's feed
(`RivalCapturedCount` → `prismsPerFeedLevel`), its stone (laid where the hole was when its fade ends, sized by the
Stoat's Mass petals) and MASS_L5_PLAN's super-shield seam (`StoneShield(status)`) need no change. One thing gets
better: the pilot can now **aim a hole at a rival's trail** to eat it, and **choose where the stone lands**, which the
fixed 100 u / 20 u spot never allowed. Q6 asks whether that wants a longer hole life.

## 7. What is removed from today's swing

| Removed | Why | Its record |
|---|---|---|
| LT's hole (the left trigger laying a hole on the left) | the reticle picks the side; LT goes to the latch hunt | git |
| The pair by two triggers within `pairWindowSeconds` (`PairPress`, `swingAhead` / `swingSide`) | one trigger cannot press two | the pair's maths stays (it runs whenever two holes are up, under Both pull) |
| `loneAhead` / `loneSide` as the hole's place | the reticle replaces them; they become the reticle's rest (`aimAhead` 100, `aimMinSide` 20) | renamed, same numbers |
| `pairTriggerMargin`, `PairLean`'s reading of two squeezes | one squeeze: the lean between two holes up comes from where they are, not two triggers | git |
| The mirrored stroke for a person (`StrokeHole` for a human press) | the reticle places the stroke | kept for the AI |
| The right stick in the flight mix (`XSum` / `YSum` / `YDiff`) and in `StickTravel` | it aims now | git |

`STOAT.md` §1's table and `Stoat.asset`'s Space `AbilityDescription` are rewritten when this is built (player text is a
serialized field, so the asset is the one place). `Stoat.asset` Space entry: `Input: 2` (`LeftStickAction`) → `1`
(`RightStickAction`).

## 8. Networking

Today every peer lays its own copy of a hole from the replicated press edge and the hull's replicated pose at that
moment. The aim point is local (the right stick does not replicate), so **the press must carry it**: the RT press
replicates the aim point **in the hull's frame at the press** (a `Vector3` offset, three floats, once per press), and
each peer lays the hole at `hull pose at the press × offset`. Every peer then agrees on the hole, as now. The squeeze
still does not replicate (it never has); the swing is flown by the simulating machine. The reticle and its forecast
stay on the pilot's machine.

## 9. The AI

AIs never draw and never use a human's input (`/vessel-ai`). The autopilot today presses a side toward the turn it
wants (`AutopilotSwing`, `aiSlingMinTurnDegrees` 20°, `aiSlingIntervalSeconds` 0.941, `aiSlingMinDistance` 123). New:
- It chooses an **aim offset in its own frame** from the turn it wants: side = the turn's direction projected on the
  aim plane, distance from the nose line = `aimMinSide` for a sharp turn up to `aimSideMax` for a gentle one, depth
  `aimAhead`. It is `StoatSlingMath.AiAim(turnAxis, turnDegrees, config)`, pure and tested.
- It presses through the same replicated press with that offset, so a peer cannot tell an AI's hole from a person's.
- It flies one-thumb (`AIPilot`'s `IsSingleStickControls` branches). **This changes how every AI Stoat steers**, so the
  Slingshot copy (`StoatSlingConfig_Slingshot.asset`) and the Regatta copy are re-checked with `stoat_orbit_sim.py
  --swing` before and after; the numbers move only if the sim shows a loss. Learning stays automatic (LOCKED): no
  person runs a learner. The AI commit carries `Plan step: <id>` from `Docs/AI_SYSTEM/AI_PLAN.md`.
- Its strokes keep the mirror rule (`StrokeHole`), since it has no reticle.

## 10. The four-icon HUD row (LOCKED)

Unchanged in count and order: four icons, one per element.

| Element | Ability | Change |
|---|---|---|
| Space | Catch Orbit (the swing; Space is reach) | control chip "RT"; reach also scales the reticle's range (section 3.1) |
| Time | Timed Slingshot | none |
| Charge | Ripple | none (the sibling plan owns Charge L5) |
| Mass | Heavy Hole | none (MASS_PLAN owns Mass and its L5) |

No fifth icon for "aim": the reticle is the aim's display, and the right-stick hint is a control hint, not an ability.

## 11. The numbers (all in `StoatSlingConfigSO`, none in code)

| Field | Starts at | What it is |
|---|---|---|
| `aimAhead` | 100 u | the aim plane's depth along the nose (was `loneAhead`) |
| `aimSideMax` | 60 u | the full stick's distance from the nose line (today's pair side) |
| `aimMinSide` | 20 u | the closest to the nose line a hole is laid (was `loneSide`); the rest point's offset |
| `aimScalesWithReach` | on | multiply the three by Space's `orbitReach` |
| `aimEaseSeconds` / `aimReturnSeconds` | 0.08 s / 0.15 s | the reticle's ease while aimed, and back to rest when the stick is let go |
| `aimDeadZone` | 0.15 | below this the stick is at rest |
| `aimFrame` | Camera | Camera (up on the stick is up on the screen) or Hull (the hull's own right / up) |

And in `StoatSwingReticleConfigSO` (look only): `aimAlpha` 0.55, `aimFailAlpha` 0.25, `aimHorizonScale` 3,
`aimForecastSqueeze` 0.5 (the turn the forecast assumes before RT is touched: half way, 97.5°).

## 12. Tests (edit mode, `Assets/_Scripts/Tests/Editor/StoatSlingTests.cs` and a new `StoatAimTests.cs`)

1. `AimPoint`: stick at rest → the last side at `aimMinSide`, `aimAhead` deep; full right → `aimSideMax` right; a
   diagonal is clamped to the unit disc; inside the dead zone → rest.
2. `AimPoint` never closer than `aimMinSide` to the nose line, for any stick.
3. Camera frame: with the camera rolled 30°, stick up moves the reticle along the camera's up, not the hull's.
4. Space: at `orbitReach` 1.4 every distance is × 1.4.
5. Replication: an offset taken at the press, applied to the same pose on another peer, lays the same world point.
6. Forecast: `PredictSwing` with the aim point as `holeA` gives the same path as the executor flying a hole laid there
   (the existing forecast test, with an aimed hole).
7. A hole aimed at full side catches at 90° and turns the squeeze's angle (the swing is unchanged by where it is laid).
8. `AiAim`: a 30° turn lays nearer the nose than a 120° turn's mirror, on the turn's side.
9. Flick turn reads only the left stick: moving the right stick alone leaves `AimGain` at 1.
10. Stroke: RT released and pressed mid-swing lays at the reticle and `swimRule` applies.
11. One cooldown: two presses inside `swingLayCooldown` lay one hole.

Plus, per the verify rule: `bash Tools/Build/unity_refcompile/run.sh`, `bash .claude/skills/ship/gates.sh`,
`check_agent_first.py`, `colour_trace.py --check`, and a play test in the editor (one-thumb feel, the reticle reads
from the chase camera, the hole lands where drawn), logged in `Docs/UNITY_VERIFICATION_CHECKLIST.md` if not run.

## 13. Build order (after Yash confirms)

1. `StoatSlingMath.AimPoint` / `AiAim` + config fields + tests (pure, no prefab).
2. Executor: the press takes an aim offset; RT only; the stroke by re-press; replication of the offset.
3. Reticle: draw design E at the aim point before placing; the dim no-catch path.
4. Prefab: `SingleStickVesselTransformer`; `StickTurnRate()` for the forecast; flick on the left stick.
5. Input: the mouse-aims switch for desktop; touch lift-to-place; hint chips; `Stoat.asset` text and `Input`.
6. AI: `AiAim`, sim before / after, retune only on a measured loss.
7. Docs: `STOAT.md` §1, `STOAT_DIPOLE.md` §1b, the Fleet Codex refresh.

Performance never changes the design (LOCKED): the reticle now draws whenever the pilot flies, not only while a hole is
up (about 390 segments for one hole's lattice, design E's measure). If that costs, the answer is cheaper drawing, never
less of it, and any cut needs Yash's yes.

## 14. Decisions, Yash 2026-12-10

Yash confirmed the artifact and said "all recommended, let's play it", with two settlements of his own (3, 6); on 1 he first chose rate, then corrected it to position the same day.

1. **POSITION, not rate** (Yash's correction, 2026-12-10, after first settling on rate: the plan's own recommended
   answer, section 3.1, stands). The right stick's position IS the hole's position on the aim plane; letting go of the
   stick returns the reticle to rest, like a thumbstick recentring. Eased over `aimEaseSeconds` (0.08 s) while aimed
   and back to rest over `aimReturnSeconds` (0.15 s). The rate version (`aimRate`, a reticle that stays where it is
   left) was built first and is removed. On touch the reticle holds its last place while the RT disc is held, so the
   lift that places the hole does not recentre it first.
2. **Desktop: the mouse aims, WASD flies** (recommended, accepted). A one-hull exception to the one-thumb mouse map,
   asked for by the hull (`IVesselStatus.AimsWithRightStick`).
3. **The straight warp stays, with no new button** (Yash's own): a second hole placed on the OTHER side of the nose
   while the first is still alive, and not yet swinging you, makes the two the pair. The pair's maths is unchanged.
4. **Strokes by re-press** (accepted): RT pressed again while a hole swings you places a stroke at the reticle.
   Letting go of RT ends the swing at once only when RT was held as a hole caught you, so a tapped stroke does not
   throw you.
5. **Touch: lift to place** (recommended, accepted). How long the aim thumb was held ramps the squeeze.
6. **A placed hole lives its full `swingSeconds` (4 s) whether or not RT is held** (Yash's own), so tap-to-place
   works. `swingReleaseSeconds` is retired. A hole that is let go of before it catches turns you by `placedSqueeze`
   (0.5: half way, 97.5 degrees); held, the live squeeze sets the turn as before. The warp a laid hole gives before
   it catches lasts only until you have flown past it, so a hole left behind gives no speed.
7. **Rest side** (recommended, accepted): a reticle nearer the nose line than `aimMinSide` is pushed out along the
   side it was last pushed to; before any push that is the right.
8. **No depth control** (recommended, accepted): the stick moves the hole across the plane at `aimAhead`.

---

Affects: Yash's Stoat swing and reticle (#2565, #2596, settled 2026-12-04, changed here at Yash's request); the sibling
latch-hunt plan (LT left free); MASS_PLAN / MASS_L5_PLAN (fit unchanged, section 6).
