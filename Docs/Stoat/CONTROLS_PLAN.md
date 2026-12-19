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

**Replaced on 2026-12-10 by section 14, decision 9:** the reticle now rests ON the nose line, and a hole placed there
turns you 0 degrees. The text below is the first build's (PR #2694), kept as the record.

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
| `aimAhead` | 85 u (100 before decision 12) | the aim plane's depth along the nose (was `loneAhead`) |
| `aimSideMax` | 35 u (60 before decision 11, 40 before 12) | the full stick's distance from the nose line: the radius of a full-tilt swing |
| `aimMinSide` | 20 u | the closest to the nose line an AUTOPILOT lays a hole (was `loneSide`); a person's reticle rests on the nose line since decision 9 |
| `aimBendFullTilt` | 1 (0.5 before decision 11) | the share of the stick's range at which a hole turns the trigger's whole turn; below it the turn is in proportion to the tilt, 0 at rest (decision 9) |
| `aimScalesWithReach` | on | multiply the three by Space's `orbitReach` |
| `aimEaseSeconds` / `aimReturnSeconds` | 0.12 s (0.08 before decision 11) / 0.15 s | the reticle's ease while aimed, and back to rest when the stick is let go |
| `aimDeadZone` | 0.2 (0.15 before decision 11) | below this the stick is at rest |
| `aimCurve` | 1.5 (new, decision 11) | the right stick's response curve: the tilt past the dead zone raised to this power (1 = in proportion) |
| `aimFrame` | Hull (Camera before decision 20) | Hull (stick up is the hull's up, around its nose, at any heading) or Camera (the camera's right / up; mirrors when the camera is not behind the hull) |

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
   side it was last pushed to; before any push that is the right. **Replaced by 9 the same day, after Yash played it.**
8. **No depth control** (recommended, accepted): the stick moves the hole across the plane at `aimAhead`.
9. **The reticle rests straight ahead, and the bend follows the tilt** (Yash, 2026-12-10, after playing #2694: "when
   Right thumbstick is released or untouched, the black hole reticle should have the black hole in such a way in any
   direction that the ultimate flight path will go forward straight, this way we can easily have forward slingshot,
   only bend path when the thumbstick is tilted"). Replaces 7.
   - **The geometry.** One hole always turns the nose TOWARD itself (a swing is a turn of 15 to 180 degrees round the
     hole), so no place beside the flight line gives a zero net turn. Two answers were possible: a full 360 degree loop
     round a hole beside the line (about 3 s of circling at cruise, the camera goes all the way round, and the swing's
     turn tops out at 180), or a hole ON the flight line that asks for no turn. **Chosen: the hole on the flight
     line.** It is the simplest thing that reads as a forward slingshot: you fly through the wireframe, it catches you
     as you pass (the swing's own catch, the hole level with you) and lets go in the same frame, so you keep the warp
     it gave you on the approach as momentum (`catchWarpFromPress`, the fling) on the heading you came in on.
     Section 3.2's worry (a hole on the nose catches head-on) was about a hole that then turns you; this one turns 0.
   - **The rule.** Each placed hole carries how straight it was aimed, `Straight` 0..1
     (`StoatSlingMath.AimStraight`): 1 at rest, falling in proportion to the tilt to 0 at `aimBendFullTilt` (0.5) of
     the stick's range. The hole's turn is the trigger's turn (`placedSqueeze` on a tap, the live squeeze while held)
     x (1 - Straight). So at rest: 0 degrees at any squeeze. A quarter tilt (15 u off the nose): half the turn, about
     49 degrees on a tap. Half tilt (30 u) and beyond: the whole turn, as before, and further tilt only moves the hole
     out (a wider swing). The bend is toward the tilted side, in any direction (up, down, diagonal).
   - **The place.** The stick's position is still the hole's place (decision 1): centre = on the nose line, `aimAhead`
     ahead; full tilt = `aimSideMax` off it. `aimMinSide` no longer pushes a person's reticle out; it is the
     autopilot's least distance only. Leaving rest has no jump.
   - **Every peer agrees with no new wire data:** `Straight` is read from the hull-frame offset the press already
     publishes.
   - **The pair** (decision 3) is unchanged: a second hole across the nose from a live one. A rest hole is on no side
     (`OppositeSides` is false for it), so it never makes a pair; it is its own straight throw.
   - **A stroke at rest** (RT again mid-swing with the stick at rest) lays a straight hole on the nose line as it is
     then; when it comes level it throws you on the heading you have at that moment. Not asked for; it falls out of
     the rule and is a way to leave a swing early. Tell us if it feels wrong.
   - **The AI** did not use the rest side. It aims with `AiAim` (`aimMinSide` to the side of its target) and is let go
     when it faces its target; its holes are laid with `Straight` 0, so its trained rows fly as before. A press for the
     warp alone on a straight leg could now be a rest hole (no 15 degree wobble); that changes its times, so it waits
     for a measured before and after.
   - **Number:** `aimBendFullTilt` 0.5 in `StoatSlingConfigSO` (1 = the whole turn only at full tilt).
10. **The reticle moves smoothly** (Yash, 2026-12-10: its movement was "very jaggery"). What caused it, from the code
    (it was not captured in the editor):
    - **The main cause: the least-side push of decision 7.** Inside a third of the stick's range (`aimMinSide` 20 of
      `aimSideMax` 60) the hole could not follow the thumb: it sat on a 20 u ring round the nose line and only its
      direction changed. A thumb crossing the centre, or the stick bouncing through centre as it was let go, threw the
      hole up to 40 u across the nose in one frame. Decision 9 removes the push, so the hole's place is continuous in
      the stick everywhere (a test sweeps the disc and the dead zone's edge for jumps).
    - **A second cause: the frame the reticle was built in.** It is one world-space mesh built from the hull's pose and
      the stick. The executor, the input reader and the hull's transformer all ran in `Update` with no set order, so
      the reticle could be drawn a frame behind the hull it hangs 100 u in front of, and a frame behind the thumb; any
      turn then shows as a shake that changes with the frame time. The aim and the reticle are now worked out in
      `LateUpdate`, after the stick is read and the hull has moved.
    - **Checked and not the cause:** the gamepad's right stick is read raw every frame (no fixed-step input); the aim
      already has a dead zone (`aimDeadZone` 0.15, its edge rescaled to the centre) and an ease (`aimEaseSeconds`
      0.08 s, the same at any frame rate), so no new smoothing number was added. The forecast's fixed step moves the
      exit arrow by about 0.2 degrees and 1 u at cruise as the hull advances (measured with a port of the forecast):
      small, left as it is. The ghost's lattice is rebuilt each frame it moves, which costs time but places it exactly.
    - If it still shakes in play, the next suspects are the camera's own motion (the aim plane's side axes are the
      camera's) and the forecast's step at warp speed; `aimEaseSeconds` is the smoothing knob.
11. **The feel pass: slower, a smaller aim area, a gentler bend** (Yash, 2026-12-10, after playing #2694 / #2695:
    "I cant go forward or even control the vessel, the mechanics are done as stated, but very uncontrollable, all the
    time its getting over aimed, we may need to slow down sensitivity, vessel overall speed, area of aim for blackhole
    spawn"). The mechanics are unchanged; only numbers moved, plus one new number (`aimCurve`). What the code and the
    numbers said was wrong (nothing was captured in the editor):
    - **He could not go forward** because in the build he played every hole turned him. The reticle rested 20 u to
      the side and a tap turned `placedSqueeze` 0.5 = 97.5 degrees (a held trigger up to 180). Decision 9 (the rest
      hole turns 0 degrees) is the fix and ships in the same PR as this pass.
    - **Over-aim, the right stick.** After decision 9 the whole turn was back at half tilt, with no response curve:
      0.3 of the stick already bent the path 34 degrees on a tap, half the stick 80, and the reticle swept 60 u (31
      degrees of view) either side.
    - **Speed against turn.** The left stick turns the hull 48 degrees a second at any speed (`steerSteadiness` 1), so
      the turning circle grows with the speed: 57 u at cruise, 107 u once a hole is laid (the warp starts at the
      press), 179 u in a swing. The hole is 100 u ahead: 1.1 s away once laid. Then the throw's speed fades over 6 s.
    - **The left stick itself is not too sharp at rest**: it already has a curve (`BaseInputStrategy.Ease`: half tilt is
      29 % of the turn) and the gamepad's own dead zone, and hands off it turns nothing. What over-steered was the
      FLICK (a quick correction doubled the turn) and the swing steer (doubled again while a hole swings you: 192
      degrees a second from the stick against the swing's own 180).
    - **Ruled out:** the autopilot never drives a person's hull; the swing only fights the stick through the swing
      steer above; the hole's reach (100 u) decides only whether a placed hole catches, not how hard it bends.

    | Number (where) | Was | Now | Why |
    |---|---|---|---|
    | `DefaultThrottleScaler` (Stoat.prefab) | 48 u/s | 42 | overall speed down (Yash asked); turning circle at cruise 57 -> 50 u |
    | `catchWarpShare` (StoatSlingConfig) | 1.15 | 0.8 | a laid hole flies you at x1.6 (67 u/s) instead of x1.86 (89); a swing at x2.53 (106 u/s) instead of x3.13 (150). Time to a laid hole 1.1 -> 1.5 s; turning circle in a swing 179 -> 127 u |
    | `aimSideMax` | 60 u | 40 | the aim area: the reticle sweeps 22 degrees either side instead of 31 |
    | `aimDeadZone` | 0.15 | 0.2 | a resting or brushed thumb aims nothing, so a press is the straight slingshot |
    | `aimCurve` (new) | 1 (none) | 1.5 | small tilts are fine: half tilt is 35 % of the way out; full tilt is still the rim |
    | `aimBendFullTilt` | 0.5 | 1 | the whole turn only at full tilt (it was back at half) |
    | `placedSqueeze` | 0.5 (97.5 deg) | 0.3 (64.5 deg) | a tapped hole's turn at full tilt. Held, the trigger still reaches 180 at full tilt |
    | `aimEaseSeconds` | 0.08 s | 0.12 | a twitch moves the reticle less |
    | `flickTurnMax` | 2 | 1.5 | a quick correction no longer doubles the turn |
    | `swingSteerGain` | 2 | 1.25 | the stick no longer out-turns the swing (4 x with the flick before, 1.9 x now) |
    | `cruiseSpeed` (StoatAnimation, look only) | 48 | 42 | the lope reads the same at the new cruise |

    The bend a TAPPED hole gives, by raw right-stick tilt: 0.3 -> 34 degrees before, 3 now; 0.5 -> 80 before, 15 now;
    0.75 -> 97.5 before, 37 now; full -> 97.5 before, 64.5 now (180 with the trigger held all the way, as before).
    - **The AI.** It reads none of the aim or stick numbers (it aims with `AiAim` at `aimMinSide`, its squeeze is its
      own, the flick and the steadiness are a person's only). It does fly the same hull, so it is slower too: in the
      model (`stoat_orbit_sim.py`, the Slingshot copy's rows, 4 courses a rung; the model's swing geometry is older
      than the shipped one, so read the change, not the seconds) its Slingshot race goes from 64 / 65 / 63 / 66 s to
      89 / 84 / 88 / 90 s at I1-I4, every race finished, no more gates missed. Not raced in the editor.
    - **Slingshot's rungs.** The course is cut for a 60 u/s cruise and a 150 u/s swing on the same 48 degree turn
      (`SlingshotCourse`), so a slower Stoat fits every corner with more room: nothing breaks, the rungs get easier
      and about a third longer. I3 and I4 (challenging, very hard) may want tighter gaps or belts to keep their
      rung; that is a re-authoring of the game, not done here, and the mode still does not touch the vessel.
    - **Regatta.** The Stoat's speed feeds `regatta_balance.py`: its place in the fleet moves with these numbers.
    - **If it is still not right, nudge these** (all in `StoatSlingConfig.asset` unless said): `aimCurve` (up = softer
      small tilts), `aimSideMax` (down = smaller aim area), `catchWarpShare` (down = slower with a hole up; 0 = no
      warp at all), `placedSqueeze` (down = a tap bends less), and the cruise, `DefaultThrottleScaler` on
      `Stoat.prefab`.
12. **A closer hole and a tighter circle** (Yash, 2026-12-10, after flying decision 11: "awesome mechanics, just make
    the turn radius and black hole distance little bit less, closer, so we get 180 degree turns easier"). Two numbers:

    | Number (`StoatSlingConfig.asset`) | Was | Now | What it does |
    |---|---|---|---|
    | `aimAhead` | 100 u | 85 | the hole is placed 15 % closer: reached 1.3 s after the press instead of 1.5 |
    | `aimSideMax` | 40 u | 35 | the swing circles the hole at the distance it passes it, so a full-tilt swing's radius is 12.5 % smaller |

    A 180 degree turn (full tilt, the trigger held all the way) is now 70 u wide instead of 80 and ends 120 u ahead of
    the press instead of 140; it turns at 174 degrees a second (152 before, under the 180 cap, so the hole is still the
    centre) and takes 2.3 s from the press instead of 2.7, inside the hole's 4 s life (a hole that is swinging you
    stays up anyway). The reticle sweeps the same 22 degrees either side (35 / 85 against 40 / 100), and at rest the
    hole is still on the nose line and turns you 0 degrees. `aimMinSide` (the AI's 20 u) is unchanged, but the AI's
    hole is also laid at `aimAhead`, so it is 15 u closer too: not measured, the model has no row for it. The turn
    still needs full tilt for its whole angle; `aimBendFullTilt` (1) is the number that would give it from less tilt.
13. **Time gives the speed back, so Regatta stays balanced** (Yash, 2026-12-10: "dont raise regatta, rather tweak
    stoat's speed to match it"). Decision 11's slower Stoat broke Regatta's balance gate
    (`author_regatta_assets.py --check`: the slowest counted hull may race at most 6.1 x the fastest). The Stoat starts
    Regatta on the top Time rung and was 7.93 x the Rhino at I1 (7.30 / 6.72 / 6.64 at I2-I4). One number:

    | Number (`StoatDipoleConfig.asset`) | Was | Now | What it does |
    |---|---|---|---|
    | `boost` Max (the warp at Time 10) | x3.125 | x4.4 | Time raises the Stoat's warp further: at Time 10 a swing flies at 180 u/s (190 before decision 11, 130 after it) |

    The warp at Time 0 (x2.5) is unchanged, so the Stoat with no Time petals flies exactly as decision 11 left it: 42
    cruise, 67 with a hole laid, 106 in a swing. Each Time petal now adds more: Time 5 is 143 u/s in a swing (118
    before this). Regatta's model: 5.86 / 5.39 / 4.96 / 4.90 x at I1-I4, under the 6.1 limit (about 5.5 before decision
    11). x4.2 is the least that passes; x4.4 leaves a margin. Not flown at Time 10, and the AI was not raced.
14. **The straight slingshot accelerates** (Yash, 2026-12-10: "Going straight through black hole to slingshot forward
    is very slow, no acceleration at all, we need to increase speed by 30 percent"). What it gave before, from the code:
    the laid hole's warp only, x1.6 of cruise (67 u/s against a 42 cruise and a turning swing's 106). All of that
    arrived within about 0.15 s of the PRESS (`boostRise` 20 a second), 85 u before the hole; at the hole nothing was
    added, because a pass that turns 0 degrees is thrown the frame it is caught and never flies the swing's own clock
    (x2.53); the throw only kept the x1.6 it already had. So the hole itself read as no boost. (`catchWarpShare` 1.15
    -> 0.8 in decision 11 had also taken the straight pass from 89 to 67 u/s.)

    | Number (`StoatSlingConfig.asset`) | Was | Now | What it does |
    |---|---|---|---|
    | `straightPassBonus` (new) | none | 0.3 | flying at a hole aimed straight, the hull speeds up from the laid hole's warp at the press to 30 % more at the hole |

    | The straight pass | Was | Now |
    |---|---|---|
    | at the press | 67 u/s | 67 u/s |
    | at the hole, and thrown on | 67 u/s | 87 u/s (x2.08 of cruise) |
    | after the throw | fades to cruise over 6 s | the same fade, from 87 |
    | time from the press to the hole | 1.26 s | about 1.1 s |

    - **A number of its own.** The bonus is x how straight the hole was aimed (`Straight`), so a hole at full tilt gets
      none and the bent swings of decisions 11 and 12 fly exactly as they did. A part tilt gets its share (half tilt:
      65 % straight, so up to 19.5 % more on the way in).
    - **The AI** lays its holes with `Straight` 0, so it gets none: its Slingshot races and the Regatta model
      (`regatta_balance.py` reads `catchWarpShare` and the dipole's boost, neither changed) are unchanged.
    - A turning swing (106 u/s) is still faster than the straight pass (87). If the straight pass should feel
      stronger still, `straightPassBonus` is the number; 0.58 would match a swing.
15. **Full tilt alone turns you round** (Yash, 2026-12-10: "we should be able to turn 180 degree just by using right
    thumbstick pushed to extreme left / right"). What stopped it short, from the code:
    - **The main cause: the angle was the trigger's, and the stick could only take from it.** A hole's turn was
      `SwingTriggerDegrees(squeeze)` (15 to 180 by RT's squeeze) x (1 - `Straight`). The tilt only ever cut that
      angle; it never asked one. A tapped RT counts as `placedSqueeze` 0.3, so full tilt and a tap turned 64.5 degrees
      (66 in the forecast, with the ease), and only RT held all the way in reached 180.
    - **A second cause: a camera that lags the turn.** The reticle is placed in the camera's right and up
      (`aimFrame` Camera). While the camera trails the hull's turn its right leans along the nose, so full tilt put the
      hole less than `aimSideMax` off the nose line (x cos of the lag) and the bend was under 1: with the fix below a
      30 degree lag would still have cut a full-tilt tap to about 137 degrees.

    The fix:
    - **The tilt asks its own turn** (`StoatSlingMath.AimedTurnDegrees`). The squeeze a hole's turn reads is the
      trigger's or `tiltTurnShare` x the bend, whichever is more, and that angle is cut by the bend as before. So at
      full tilt a tap turns `swingMaxDegrees` (180); at rest a hole still turns 0; a held trigger still asks more at
      part tilt. Each hole carries it (`SwingPull.TiltTurn`), so the swing, the forecast and the reticle's ghost read
      the same rule.
    - **Full tilt is always the rim** (`StoatSlingMath.AimOffset`): the stick's direction is laid flat on the plane
      across the nose and its push kept whole, so the camera's lag no longer shortens the reach (the hole stays on the
      plane `aimAhead` ahead, decision 8).

    | Number (`StoatSlingConfig.asset`) | Was | Now | What it does |
    |---|---|---|---|
    | `tiltTurnShare` (new) | none (0) | 1 | how much of the turn the tilt asks on its own: 1 = full tilt turns 180 on a tap; 0 = the trigger alone, as before |

    The turn a TAPPED hole gives, by raw right-stick tilt (forecast at the shipped numbers, 106 u/s in the swing):

    | Raw tilt | Before | Now |
    |---|---|---|
    | 0 (rest) | 0 | 0 |
    | 0.3 | 3 | 3 |
    | 0.5 | 15 | 15 |
    | 0.75 | 38 | 64 |
    | 1 (full) | 66 | 179, about 82 u wide, ending about 105 u ahead of the press |

    - Up to about 0.55 of the stick nothing changes (the tilt's own turn is under a tap's there), so the feel pass's
      gentle small tilts stay. The last part of the throw now carries the U-turn.
    - **The AI** is unchanged: its holes are laid with `TiltTurn` 0 (and `Straight` 0) and aimed by `AiAim`, which does
      not go through `AimOffset`; it is let go when it faces its target, as before.
    - The aim eases over `aimEaseSeconds` (0.12 s): a stick slammed to the side and RT tapped in the same instant lays
      the hole a little short of the rim (92 % of the way out after 0.3 s), so a little under 180. Hold the stick a
      moment, or lower `aimEaseSeconds`.
15. **The straight slingshot, 20 % faster again** (Yash, 2026-12-12: "the forward slingshot need to be more fast, by
    20%"). The same number, the same ramp into the hole and the same fade after it.

    | Number (`StoatSlingConfig.asset`) | Was | Now |
    |---|---|---|
    | `straightPassBonus` | 0.3 | 0.56 (1.3 x 1.2 = 1.56) |

    | The straight pass | Before decision 14 | Decision 14 | Now |
    |---|---|---|---|
    | at the press | 67 u/s | 67 u/s | 67 u/s |
    | at the hole, and thrown on | 67 u/s | 87 u/s | 105 u/s (x2.5 of cruise) |
    | time from the press to the hole | 1.26 s | 1.1 s | about 1.0 s |

    - The straight pass now all but matches a turning swing (106 u/s); it is still just under it. Past 0.58 the
      straight pass would be the fastest thing the Stoat does.
    - A half tilt gets its share (65 % straight: up to 36 % more on the way in). A hole at full tilt and every AI's
      hole still get none, so the bent swings, the AI's races and the Regatta model are unchanged.
16. **The left stick corrects a swing** (Yash, 2026-12-12: "IF we place a black hole in wrong place, and we are
    slingshoting, then the left thumbstick should be able to recorrect our flight direction ... I dont want snappy,
    jaggery experience, so do something smooth in control precise and fun").

    **Why the stick could not do it before.** In a swing the hole turns the hull at about 174 degrees a second, and it
    keeps pulling until IT has pulled its whole angle (up to 180), whatever the hull's heading is by then. The left
    stick only added its own turn on top: 48 degrees a second x `swingSteerGain` 1.25 = 60 (90 on a fast flick,
    `flickTurnMax` 1.5). So a full, held counter-push took a third off the turn at most, the hole never let go sooner,
    and because the stick is eased a half push took off about a tenth. The stick fought the hole; it did not steer it.

    **What it does now.** The stick's push along the swing's turn is read every frame, eased, and changes the angle
    the hole pulls for:

    | Number (`StoatSlingConfig.asset`, all new) | Value | What it does |
    |---|---|---|
    | `swingCorrectCut` | 0.3 | a full push AGAINST the turn takes this share of the hole's turn away: it lets go sooner |
    | `swingCorrectAdd` | 0.15 | a full push WITH the turn adds this share |
    | `swingCorrectEaseSeconds` | 0.18 | the correction follows the stick over this long |
    | `swingCorrectDeadZone` | 0.1 | a push under this corrects nothing |
    | `swingCorrectCurve` | 0.6 | under 1 gives a half push a fair share (the stick it reads is already eased) |

    | A 180 degree swing, left stick held | Before | Now |
    |---|---|---|
    | hands off | 180 | 180 |
    | full against | about 118 | about 83 (a little over half gone) |
    | half against | about 162 | about 143 |
    | full with | 180, a tighter circle | about 207 |

    **Why it is smooth.** (1) The correction eases toward the stick over 0.18 s: one frame of a full jab moves it 9 %,
    under 6 degrees of a full turn, so nothing happens in a frame. (2) An early end is the swing's ordinary throw: the
    hull's turn rate dies away over `swingEaseSeconds` (0.2 s) and the swing's speed is kept as momentum, exactly as at
    the end of any swing. (3) The throw is one-way, so the hull cannot flicker between the hole and free flight.
    (4) After the throw the stick is already turning the hull the way it was pushed, so the exit carries on toward the
    stick. Every swing starts uncorrected and eases in, so a stick already held does not jump it.

    - A push up or down out of the swing's plane is not a correction; it steers as before (`swingSteerGain`).
    - A straight slingshot turns 0 degrees, so there is nothing to correct; bent swings with the stick at rest fly
      exactly as tuned. The AI's swings are never corrected.
    - **To nudge:** `swingCorrectCut` (how forgiving: 0.5 leaves a third of the turn), `swingCorrectEaseSeconds` (lower
      is quicker and sharper, higher is softer), `swingSteerGain` (how hard the stick itself turns you in a swing).
    - Not flown. Two holes pulling opposite ways are not corrected.
17. **The correction is stronger** (Yash, the same day, after flying decision 16: "if I setup a full 180 turn, then while
    swinging the black hole, I can't stop earlier, it still turns me lot more than I want to. We need to increase the
    strength of the correction").

    **Why it could not stop.** The most a full counter-push took off was 30 % of the hole's turn, so pushing half way
    round a 180 still left the hole pulling to 126; and after the hole let go, the turn coasted on for another 0.2 s
    (about 35 degrees). Pushed with the hull 58 degrees round, it ended at about 121.

    | Number (`StoatSlingConfig.asset`) | Was | Now | What it does |
    |---|---|---|---|
    | `swingCorrectCut` | 0.3 | 1 | a held full counter-push takes the whole of the hole's remaining turn: it lets go as soon as the eased correction gets there |
    | `swingCorrectTailCut` (new) | none | 0.6 | after the throw, a full counter-push takes 60 % off the time the turn coasts on (0.2 -> 0.08 s) |
    | `swingCorrectEaseSeconds` | 0.18 | 0.12 | the correction answers the stick sooner |
    | `swingCorrectCurve` | 0.6 | 0.45 | a half push now gives half the correction (0.4 before) |

    | A 180 degree swing, full counter-push started with the hull this far round | Decision 16 | Now |
    |---|---|---|
    | from the catch | ends about 83 | ends about 11 |
    | 20 degrees | about 101 | about 44 |
    | 58 degrees | about 121 | about 84 |
    | 101 degrees | about 148 | about 125 |

    (Stepped through with the shipped numbers, not measured in play.) What is left after the push, about 25 degrees,
    is the hull's own turning momentum being eased out; taking that away too would be the snap Yash asked not to have.
    A half push from 58 degrees ends about 105. It is still eased: one frame of a full jab moves the correction 13 %,
    and the throw is still one-way. **To nudge:** `swingCorrectEaseSeconds` (lower stops sooner and sharper),
    `swingCorrectTailCut` (higher stops sooner after the throw), `swingCorrectCurve` (lower gives a light push more).

18. **The chase camera has three distances, and the straight slingshot is 10 % faster again** (Yash, 2026-12-12).
    The default chase (`StoatCameraSettingsSO`) is unchanged. The camera pulls back while the Stoat turns, by how far
    the turn goes, and pushes in on the straight slingshot. Most of the push-in comes from a wider view, so at the
    fastest moment the player still sees ahead.

    **What drives it.** In a swing the camera reads the swing's PLANNED turn: the hole's angle for the pass, with the
    left stick's correction already in it (`StoatSlingExecutor.PlannedTurnDegrees`). So the camera starts opening when
    the swing starts, not once the hull is already round, and a swing cut short by the stick closes it again. Any other
    turn (the stick, the swing's coast after the throw) counts as its turn rate x `turnRateLookSeconds`. Two holes
    pulling against each other fly straight, so they do not open it. The straight channel is the straight slingshot's
    own ramp (`StraightPassBonus / straightPassBonus`, 0 at the press, 1 at the hole). Both channels ease toward their
    target: 95 % of the way in `openSeconds` moving away from the default, in `settleSeconds` coming back. Only the
    local player's own Stoat moves a camera (`CameraManager.ActiveRigFollowing`). No other vessel or mode changes.

    | Number (`StoatChaseCameraConfig.asset`, all new) | Value | What it does |
    |---|---|---|
    | `turnDistanceScale` | 1.9 (was 1.45) | the camera's distance at a full turn, x the default chase distance |
    | `turnFullDegrees` | 150 (was 180) | the turn that pulls it all the way back |
    | `turnDeadZoneDegrees` | 8 (was 20) | a turn under this moves nothing |
    | `turnCurve` | 1 (was 1.4) | 1 = straight line; above 1, a half turn pulls back less than half |
    | `turnRateLookSeconds` | 0.5 | a turn that is not a planned swing counts as its rate x this |
    | `straightFieldOfViewAdd` | 20 degrees (was 12) | the view's widening at the hole of a fully straight slingshot |
    | `straightDistanceScale` | 0.82 (was 0.92) | the extra pull-in on top of the widening's own |
    | `openSeconds` | 0.3 (was 0.4) | easing away from the default chase |
    | `settleSeconds` | 0.9 | easing back to it (slower, so quick corrections do not pump the camera) |

    | The camera, at the default 90 degree view | Distance behind the hull | View | Hull on screen |
    |---|---|---|---|
    | default chase | about 14.8 u | 90 degrees | as framed |
    | stick turn (60 degrees a second) | about 16.9 u (x1.14) | 90 | about 12 % smaller |
    | 90 degree swing | about 22.5 u (x1.52) | 90 | about 34 % smaller |
    | 150 degree swing or more | about 28.1 u (x1.9) | 90 | about 47 % smaller |
    | at the hole of a straight slingshot | about 8.5 u (x0.57) | 110 degrees | 22 % bigger, with more of the world round it |

    The Stoat's chase keeps its hull the same size as the view widens (`framingFieldOfView` 68 moves the camera nearer
    as the view widens). So the 20 degrees on their own bring the camera from 14.8 to 10.4 u, and the 0.82 pull-in makes
    the hull itself 22 % bigger. Forecast from the shipped numbers, not measured in play.

    | Number (`StoatSlingConfig.asset`) | Was | Now |
    |---|---|---|
    | `straightPassBonus` | 0.56 | 0.72 (1.56 x 1.1 = 1.716) |

    | The straight pass | Decision 15 | Now |
    |---|---|---|
    | at the press | 67 u/s | 67 u/s |
    | at the hole, and thrown on | 105 u/s | 116 u/s (x2.75 of cruise) |
    | time from the press to the hole (85 u) | about 1.0 s | about 0.96 s |

    - **The straight slingshot is now faster than a turning swing** (106 u/s), which Yash accepted in the brief. AI
      holes are laid with Straight 0 and get none, so the AI's races and the Regatta model are unchanged
      (`regatta_balance.py` re-run, below).
    - **The Lookout still wins.** Its view is a spectate pose that replaces the chase pose while it is up, and the
      camera fades the widening out as that pose blends in (`CustomCameraController.VesselFieldOfView`). Its reticle
      reads the camera's live field of view, so it sizes itself correctly either way.
    - **The swing reticle stays readable.** It hangs about 85-100 u ahead of the hull, so pulling the camera back by up
      to 13 u at a 150 degree swing makes it about 12 % smaller on screen. A wider view makes it smaller still on the
      straight slingshot, but it is nearer by then.
    - **The hook** is one value on `CustomCameraController`, `VesselFieldOfViewAdd`, beside the existing
      `VesselDistanceScale`. Both apply at the point of use and reset with the follow target. Whatever else sets the
      field of view (the graphics setting, the third eye) keeps its own value underneath. No camera prefab or
      `CameraSettingsSO` changed.
    - **To nudge:** `turnDistanceScale` (how wide a 180 opens), `straightFieldOfViewAdd` (how much the straight
      slingshot widens: at the default 90 degree view, 20 reaches 110), `settleSeconds` (how long the camera
      takes to come back; lower is tighter, higher is calmer through chained swings).
    - **Raised the same day (Yash, 2026-12-12, after flying it):** "I don't see it working... increase it a little
      more." The first numbers (x1.14 at a 90 degree swing, +12 degrees and x0.92 on the straight) were too small to
      notice. The hook was checked and is wired. The numbers above are the raised ones; each row says what it was.
    - Not flown at the raised numbers. Only the editor can judge whether 110 degrees reads as speed or as a fish-eye on a
      phone screen.
19. **The correction works the same at any turn speed** (Yash, 2026-12-12, after flying decisions 16 and 17: "still it
    is hard to recorrect direction during a high speed turn, we need to be able to redirect correctly during any turn
    speeds").

    **Why it weakened with speed.** Every part of the correction was a TIME: the stick was followed over 0.12 s, and the
    turn coasted for 0.08 s after the hole let go. Degrees are rate x time, so the faster the swing turned, the further
    the hull ran on after the same push: about 11 degrees in a swing turning 60 a second, 18 at 100, and 29 to 30 at 174
    to 180, which is where nearly every Stoat swing turns (the hole's pull is capped at 180). The stick's own steering
    is a fixed 60 degrees a second too, so it also counted for less the faster the hole turned you.

    | Number (`StoatSlingConfig.asset`, both new) | Value | What it does |
    |---|---|---|
    | `swingCorrectReferenceRate` | 100 | the correction's times are for a swing turning this fast; a faster swing gets them shorter and a slower one longer, so they are the same ANGLE of turn at any rate (held between a quarter and twice) |
    | `swingCorrectRateCut` | 0.5 | a full push against the turn also takes this share of the swing's own turn rate away at once: an effect in degrees a second that grows with the swing |

    | Degrees the hull still turns after a full counter-push (the hole half way through a 180) | Before | Now |
    |---|---|---|
    | swing turning 60 a second | 11 | 16 |
    | 100 a second | 18 | 17 |
    | 174 a second (an ordinary swing) | 29 | 19 |
    | 180 a second (the cap, top speed) | 30 | 19 |

    (The executor's steps run in a test, `ACounterPush_StopsTheTurnInTheSameAngle_AtAnyTurnSpeed`, without the stick's
    separate steering, which takes a few more degrees off; not measured in play.) Pushed earlier or later in the swing
    it is 17 to 20 degrees.

    - **Still smooth.** Nothing is instant: at 174 a second the stick is followed over 0.07 s and the turn eases out
      over 0.05 s, about 4 and 3 frames. In degrees of turn the shape is the one decision 17 has at 100 a second.
      A slow swing is now a little softer than it was (16 against 11), the price of one angle everywhere.
    - Hands off, and for every AI, the swing is exactly as it was: every new term is x 1 at no correction.
    - **To nudge:** `swingCorrectReferenceRate` (lower stops every swing in fewer degrees, and sharper: 80 gives about
      15), `swingCorrectRateCut` (higher slows the turn harder the moment you push), `swingCorrectTailCut`.
    - Not changed: the stick's own steering in a swing stays a fixed rate (`swingSteerGain`); it also steers out of the
      swing's plane, so scaling it with the hole's rate would change ordinary steering.

20. **The reticle is read in the vessel's own frame** (Yash, 2026-12-13: "if we rotate 180 degree from the previous
    direction ... the input of up points the reticle downward, entire input directions get flipped in right thumb
    stick. We need to make it calculate based on vessel's forward").
    - **Cause.** `aimFrame` was Camera: the reticle's right and up were `Camera.main`'s, carried into the hull's
      frame. That is right only while that camera sits behind the hull with the hull's up. Whenever it does not (it
      trails a swing, or `Camera.main` is not the rig that follows this hull) the stick's directions lean, and with
      the camera facing back along the nose they mirror.
    - **Fix.** `aimFrame` is Hull, in the asset and as the field's default: stick up is the hull's up and stick right
      its right, on the plane across its nose (`StoatSlingMath.AimPlaneAxes`, asked every frame from the hull's
      rotation now). The same stick gives the same offset at any heading, pitch or roll, so nothing changes as the
      hull passes vertical. The chase camera follows the hull's rotation, so once it has settled behind the hull
      stick up is up on the screen too; while it still trails a sharp swing the reticle stays true to the hull, not
      to the screen.
    - **What already used the hull's frame, unchanged:** the rest place (on the nose line), the placed hole, the
      straight share and the reticle's drawing all read the one hull-frame offset; a remote peer reads the owner's.
      The AI's aim was never the stick's.
    - **Not changed: the Lookout's omni hunt reticle.** It shares no code with this. It picks on the screen, in the
      look-around camera's own frame, which is the view the stick is turning there.
    - Tests: `TheSameStick_IsTheSamePlaceInTheVesselsFrame_AtAnyHeadingPitchOrRoll` (headings 0, 90, 180, half and
      full pitch loops, either side of vertical, rolls of 90 and 180, a mixed pose) and
      `TheCamerasFrame_IsWhatFlipped_AndTheShippedSettingIsTheHulls`. Not flown.

21. **The bite aims where the reticle aims** (Garrett, via Yash, 2026-12-19: one reticle for fauna and holes alike).
    - **Before.** LT locked the prey nearest the middle of the screen (a 12 degree cone round the chase camera's
      forward), whatever the right stick did. The reticle aimed only the hole.
    - **Now.** The cone's axis turns from the middle of the screen toward the line from the camera through the reticle's
      world point (the hole a press would place, `StoatSlingExecutor.TryGetPilotAim`), by how far the right stick is
      pushed (`StoatLatchMath.ReticleAxis`). At full tilt it passes through the reticle, even while the chase camera
      still trails a sharp swing (first built as the nose-to-reticle turn applied to the camera's forward; Codex's
      review on #2965 showed a lagging camera then aimed off the reticle). Full tilt is 22 degrees off the nose (85
      ahead, 35 out), past the 12 degree cone, so a pushed stick bites what is beside the reticle and no longer what is
      straight ahead. The existing lock ring shows the pick; no new UI.
    - **At rest it is exactly the old aim**: the stick's tilt is zero, so is the turn.
    - **One dial:** `latchReticleShare` in `StoatLatchConfig.asset` (1 = through the reticle at full tilt, 0 = the old
      middle of the screen). The cone, range and score are unchanged.
    - **Unchanged:** the AI's latch (no reticle: its nose, as before), a remote peer (only the hull's simulating
      machine aims), a mode that does not fly the swing (no reticle drawn: the middle of the screen), and the Lookout's
      omni hunt reticle (its own code, picks on the screen in its own camera; the latch stands down while it is up).
    - Tests: `StoatLatchReticleAimTests` (stick left, right, up, down picks the fauna along the reticle; at rest the
      fauna ahead and the exact old axis; the same after a half turn, a roll and a pitched pose; a camera 15 degrees
      off the nose still bites under the reticle; at full tilt the axis is the eye-to-reticle line). Not flown.

---

Affects: Yash's Stoat swing and reticle (#2565, #2596, settled 2026-12-04, changed here at Yash's request); the sibling
latch-hunt plan (LT left free); MASS_PLAN / MASS_L5_PLAN (fit unchanged, section 6).
