> **2026-12-10 - LT IS THE NECK LATCH; THE RIPPLE IS RETIRED (Yash).** Charge is now the neck latch, labelled Neck Bite in the game (level 5 Big Game):
> the left trigger lunges at the creature or rival nearest the middle of the screen and bites it. `StoatRippleExecutor`
> left the prefab, so a collapsing hole throws nothing, and LT no longer lays the left hole (`StoatSlingLeftAction` is
> bound to nothing). Everything below that names the ripple, Siphon or the left trigger's hole describes the kit before
> this date. As built: `STOAT_LATCH.md`.
>
> **2026-12-03 - A HOLE PER TRIGGER, AND THE PAIR (Yash: "if we press both LT and RT, then spawn two black holes ...
> maneuver towards the middle of those two black holes, and that will pull us faster and then shoot us forward more
> faster").** LT owns the left hole and RT the right; a hole is up while its trigger is held and collapses 0.35 s after it
> is let go. With both up, flying between them cancels their pulls: no turn, and a throw 30% faster than a single swing
> through the exact middle. Later that day Yash asked for the pair to be the ACCURATE option: a pass about the middle now
> flies straight (`pairStraighten` 0.9) and only one close by a hole bends; a lone hole still bends in full. The hole on the nose line (#2533, 2026-12-02) was dropped the next day: the hole is back on the pressed
> side. Mechanics: `STOAT_DIPOLE.md` §1b "The pair".
>
> **2026-11-21 - THE SWING IS THE ONLY SLINGSHOT, FOR EVERY PILOT (Yash: "make sure all AI uses our latest slingshot
> mechanics, and delete all other old pathfinding and other mechanics").** A press lays ONE small black hole ahead and to
>
> **2026-12-03 - THE TRIGGER PICKS THE TURN, THE HOLE IS ITS CENTRE, AND THE PILOT SEES WHERE IT THROWS THEM (Yash).** A
> trigger's squeeze is its hole's turn ("left trigger press amount proportional to turn degree"): a touch 15°, all the
> way 180°. The swing starts level with the hole (`swingCatchDegrees` 90) and turns up to 360°/s, so it circles the hole at
> your closest distance ("the black hole need to be the epicenter"). With both holes up, squeeze one harder and space bends
> its way, the other hole dampening the bend; about even (within `pairTriggerMargin` 0.2) the pass flies straight. The
> stick only flies the hull. The SWING RETICLE (`StoatSwingReticle`, design E of
> https://claude.ai/artifact/RBRCSirr2rnhdoNHWTibLe) shows the pilot flying the hull, and nobody else, a faded space-time
> lattice round each hole, the path the swing will fly and its exit, and a fan of the exits a moving trigger offers.
>
> 2026-11-21 (kept below as it was written): the pressed side (RT right, LT left); passing beside it turns your heading
> toward it; the stick picked the exit angle live (the trigger does since 2026-12-03); the swing's own speed-up is the one slingshot, kept as momentum (`swingKickShare` 0). Every AI Stoat flies the same
> swing in every mode. **Nothing was drawn for any pilot (2026-11-22, Yash: "I dont need to see the drawing line either"):**
> no reach ring, no exit line, no path; the swing reticle of 2026-12-03 is the one thing drawn since, for the local pilot. The field dipole and its predicted path, Time 5's
> Foresight, the catch orbit and its aimed exit, the skim sling, the trampoline and the crystal style are DELETED from the
> code, the assets, the tests and the tools; their record is in git (`STOAT_DIPOLE.md` §6). The omni crystal's ability is
> Fulmen. The mechanics are `STOAT_DIPOLE.md` §1b-§1e; this file is the hull, the prefab and the phone.

> **Naming.** Player-facing, the Stoat lays a small **black hole**. In code it is the black-hole system's own type
> (`BlackHole`, `HolePolarity.Sink`), spawned through `BlackHoleRegistry.Spawn` and owned by the Stoat that laid it.

`VesselClassType.Stoat = 15`. A two-thumb hull whose ONE ability lays a small black hole beside its line and swings round
it: that turn, kept as speed, is the **slingshot**. Its second input is the Sparrow's **stop**, verbatim.

**Size (2026-10-13):** the root Transform is scaled **0.8** (`author_stoat_assets.py` stage 5, `HULL_SCALE`):
the drawn hull, its colliders and skimmers shrink together; `WarpFieldVesselScaler` keeps it as the rest scale.

Its game is **Slingshot** (`GameModes.Slingshot = 64`, `Arcade/SLINGSHOT.md`): a two-lap circuit race where the swing is
the only speed past cruise. The black hole itself — the pull on prisms, the lens, the tides — is documented in
`Docs/BLACK_HOLE.md` and not repeated here.

## 1. The loop — the swing (2026-11-11; one slingshot 2026-11-19; a hole per trigger and the pair 2026-12-03; swimming strokes and the smooth feel 2026-12-04; the placed hole 2026-12-10)

### The placed hole: one thumb, one trigger (Yash, 2026-12-10; `Docs/Stoat/CONTROLS_PLAN.md`) — READ THIS FIRST

This replaces the two-trigger input described in the rest of this section. The swing itself (the catch, the turn, the
fling, the warp, the pair's maths, the strokes) is unchanged; only WHERE a hole is laid and WHAT lays it changed.

| Input | What happens |
|---|---|
| **Left stick** | flies the hull, one thumb: pitch, yaw and bank, at full throttle (`StoatVesselTransformer`: the base vector flight on the Stoat's warp clock, only the stick it reads changed) |
| **Right stick** | its POSITION is the hole RETICLE's place (eased `aimEaseSeconds` 0.12 s; `aimDeadZone` 0.2; the tilt past it raised to `aimCurve` 1.5, so a small tilt is a small move) on a plane `aimAhead` 85 u ahead, out to `aimSideMax` 35 u (100 and 40 before decision 12), all × Space; let go and it returns to rest in `aimReturnSeconds` 0.15 s, ON the nose line (Yash, 2026-12-10: at rest the path goes straight on). Read in the hull's own frame (`aimFrame` Hull, Yash 2026-12-13): stick up is the hull's up and stick right its right, around the nose, at any heading or roll |
| **RT press** (`InputEvents.RightStickAction`, 1) | places a black hole at the reticle; it lives its full `swingSeconds` 4 s whether RT is held or not |
| fly past it | it swings you: a hole not held turns `placedSqueeze` 0.3 (64.5°); hold RT and the squeeze picks the angle as before. **The bend follows the tilt:** that turn × how far the right stick was tilted when the hole was placed, the whole turn only at full tilt (`aimBendFullTilt` 1; the feel pass of 2026-12-10, `Docs/Stoat/CONTROLS_PLAN.md` decision 11). Placed at rest it turns 0°: you fly through it and are thrown straight on, keeping the warp (the forward slingshot) |
| **RT release** | mid-swing, and only if the swing was caught during this hold: lets you go at once. A tap never throws |
| **RT again, on the other side of the nose, the first hole still up** | THE PAIR, the straight warp (`StoatSlingMath.OppositeSides`); no window, no second button |
| **RT again while a hole is swinging you** | a swimming stroke, laid at the reticle |
| **a third RT** | replaces the older hole |
| **LT** | nothing of the sling: free for the neck latch (`Docs/Stoat/CHARGE_PLAN.md`) |
| **Mouse and keys** | WASD flies, the mouse moves the reticle (`IVesselStatus.AimsWithRightStick`), the RT key places |
| **Phone** | a thumb flies; hold the RT disc and drag to aim, lift to place (`touchPlacesOnLift`) |

The reticle is the placed hole's wireframe (a ghost hole with its horizon rings, `StoatSwingReticleConfigSO.aimAlpha`),
the bent space-time round it and the arrow along the path the swing would fly; it is drawn while a hole can be placed.
A hole flown past without a swing lives on (it still eats prisms) but gives no press warp. An AI has no stick: it
aims on the side its target is on (`StoatSlingMath.AiAim`, `aiAimSharpDegrees` 0 = 20 u aside, the trained place) and
taps RT. Retired rows: `swingAhead`, `swingSide`, `loneAhead`, `loneSide`, `pairWindowSeconds`, `pairTriggerMargin`,
`swingReleaseSeconds`, `aiWarpPressesPair`. Wherever the text below says "LT", "the pressed side", "both triggers" or
"the release delay", read the table above.

| Input | What happens |
|---|---|
| **LT press** (`InputEvents.LeftStickAction`, 2) | a LONE black hole is laid at once `loneAhead` 100 u ahead and `loneSide` 20 u to the LEFT of where the hull is at the press (Yash, 2026-12-05: a TURN hole, see "Lone turn, paired warp" below), and stays up while LT is held; RT's hole is left alone; if the hull was holding still (X) the stance ENDS — a swing is a launch |
| fly past it | within `swingReach` (100 u × Space) and once the hole is level with you (90° off the nose), it swings your heading toward itself (ω = v / d, ≤ 180°/s: a circle round the hole, eased in and out, see "The smooth feel" below) until you have turned the angle LT's squeeze asks (a touch 15° .. half way 97.5° .. all the way 180°, read every frame), then lets you go on that heading, keeping the swing's warp as momentum |
| **LT release** | while it swings you: let go at once; otherwise the hole collapses `swingReleaseSeconds` 0.35 s later (held, it stays until passed or `swingSeconds` 4 s) |
| **RT** (`RightStickAction`, 1) | the mirror: its own hole, on the right |
| **the other trigger, mid-swing** | a SWIMMING STROKE (below): the new hole is the swinging one mirrored across your up-forward plane, a little forward, at the same distance |
| **LT + RT within `pairWindowSeconds` 0.1 s** | THE PAIR: the second press moves the first trigger's lone hole and lays both `swingAhead` 120 u ahead and `swingSide` 60 u aside of where the hull is then. Fly between them: each pulls the nose its own way, so through the middle they cancel — no turn, the flight clock `pairSpeedBonus` 25% higher in the pass, and a throw `pairFlingShare` 30% faster than a single swing's. About the middle the pass flies STRAIGHT (`pairStraighten`): within about 12 u of the middle of a 70 u gap it bends under 3°, and a hole laid a moment late barely skews it. Close by one hole its bend comes back. The TRIGGERS lean it: squeezed within `pairTriggerMargin` 0.2 of each other they count as even; squeeze one harder and space bends its way, the softer trigger's hole dampening the bend by the difference (`PairLean`). The stick only flies the hull here |
| **X** (`Button1Action`, 6) | `StoatHoldAction` — `ToggleTranslationModeActionSO` in **Sparrow** mode: stop translating and stop laying prisms; press again to move |

**Swimming strokes** (Yash, 2026-12-04: "swim into the space time by spawning left right left right ... like swimming
with both hands"). Press the other trigger while a hole is up, has had you within its reach and is within 2 × its reach
(`StoatSlingMath.Strokes`), and its hole is not laid ahead: it is the other hole MIRRORED across the hull's current
up-forward plane, leaned `swimLeanDegrees` 20° toward the nose and never past it, at the same distance, capped at
`swimMirrorReachShare` 0.9 × the reach so it always catches (`StrokeHole`). Every peer lays the same hole from the replicated
press, because "within reach" is tracked on every peer. What happens to the old hole when the stroke catches is
`swimRule`, and both are built:
- **Hand-over** (default): the stroke's catch collapses the old hole (no throw; its Charge ripple goes off) and the swing
  goes on round the new one. Left, right, left, right.
- **Both pull**: the old hole keeps pulling and its turn counts again from the catch, so the two are a pair and the pair
  rules decide (the harder trigger bends space its way; even squeezes fly on between them: fast strokes swim straighter).
  Letting go of one trigger while the other swings you collapses only that hole, with no throw, and a stroke's old hole
  left 2 × its reach behind collapses alone (`StrokeDropsFar`).
The rules touch only stroke holes: an ordinary pair laid ahead flies exactly as before.

**Lone turn, paired warp** (Yash, 2026-12-05: "if only LT / RT is pressed, then we create 1 black hole only and positioned
little closer to the ship ... to actually turn the vessel"; "Slingshot straight should be performed by LT and RT pressed
together"). One trigger lays ONE hole at once, `loneAhead` 100 u ahead and `loneSide` 20 u to its side: you curl round it
and come out turned by what the squeeze asks. The other trigger pressed within `pairWindowSeconds` 0.1 s, the first still
held (`StoatSlingMath.PairPress`), makes THE PAIR: the lone hole is MOVED (not collapsed, so no Charge ripple) and both are
laid `swingAhead` / `swingSide` from the hull's pose at the second press, for the straight warp between them. Later, the
other trigger is a lone hole or a stroke as before. The SPAWN RATE is Charge's (`swingLayCooldown`, `LayReady`): a hole
waits 0.3 s after the last at rest, 0.1 s at Charge 10 (floored 0.05 s); the pair's second hole never waits. The pilot's
reticle draws the pair as ONE lattice: the first hole's lattice eases over `pairMergeSeconds` 0.4 s
(`StoatSwingReticleConfig`) into one centred between the holes and pinched by both (`StoatSwingReticle.MergedLattice`).
Every peer decides lone / pair / stroke / cooldown from the replicated presses, so a press whose timing lands on a
window's edge can differ between machines (untested in multiplayer). Designed and played first on the artifact
https://claude.ai/artifact/VZYFLzf9hhq4i29ybSAxGj (Yash set 100 / 20, 0.1 s and Both pull there).

**Slower, and easier to aim** (Yash, 2026-12-05: "reduce the overall speed of the vessel by 20% ... normal speed 20%
reduce, boost speed is 20% reduce"; "swifting my thumbstick ... should rotate more ... moving my thumbstick slowly ...
slow down its rotation"; "it's harder to aim if I wanna ... pitch up and pitch down"; "I don't want to lose my freedom of
180-degree turns"). Three changes, played first on the artifact https://claude.ai/artifact/VZYFLzf9hhq4i29ybSAxGj:
- **Every speed 20 % slower.** Stoat.prefab's `DefaultThrottleScaler` is 48 (60 before). **Slower again on 2026-12-10**
  (Yash, after flying the aimed hole: "slow down ... vessel overall speed"): the cruise is 42 and `catchWarpShare` 0.8, so a
  laid hole flies you at 67 u/s and a swing at 106 (89 and 150 before); the lope reads 42. The warp, the pair's bonus and the
  kicks are all multiples of the engine's speed, and the swing turns you at v / d, so the one cruise carries every speed
  with it, and the swing's curve keeps its shape. The lope (`StoatAnimation.cruiseSpeed`) reads 48 too. The Slingshot
  course stays cut for 60 (`SlingshotCourse.StoatThrottleScaler`): a slower hull turns tighter, so every corner stays flyable.
- **Flick turn.** How fast the thumbs MOVE (`StickTravel` on the eased sticks, eased over `flickEaseSeconds` 0.15 s) raises
  the stick's turn up to `flickTurnMax` 1.5 × (2 × before 2026-12-10) at `flickTravelRate` 5 travel a second (smoothstep below; `AimGain`). A slow,
  steady thumb turns at the plain rate, so a small correction stays small.
- **Swing steer, and the arrow follows the sticks.** While a hole swings you the sticks turn `swingSteerGain` 1.25 × as fast (2 × before 2026-12-10: with the flick it was 4 ×, more than the swing itself),
  so you can lift the swing out of its plane and aim the exit. The trigger still sets how far the hole turns you (up to
  180°). The reticle's forecast (`PredictSwing` with a steer rate, `StoatSlingExecutor.StickSteerRate`) flies the sticks as
  they are held, so the path and the exit arrow move as you steer.
The gain folds into the one turn writer, the pathfinder's `ExternalTurnRateMultiplier`, after `SteerScale`, and only for a
person's thumb: an AI's turn is unchanged (its speed is 20 % slower like everyone's).

**The smooth feel** (Yash, 2026-12-04: "gradual slurping ... buttery"). The hull's turn rate is no longer the holes' rate
applied at once: it eases toward it (`EaseTurn`, exponential with `swingEaseSeconds` 0.2 s, the same at any frame rate)
and after the throw it eases out (`StepTurnTail`), so the nose never jumps. Because easing lags, a hull drifting off the
circle is held on it (`HoldCircle`: a hole fallen behind 90° pulls up to 3 × harder, one ahead down to 0.25 ×,
`swingHoldGain` 3), and the swing is wider and slower: holes 75 u out, reach 100 u, at most 180°/s (about 145°/s at a
swing's 188 u/s, so the hole stays the centre). The forecast flies the same eased loop and reports the heading the turn
SETTLES on (`Settled`); the autopilot lets go early by the turn still to come (`EaseTail`). Measured in the artifact's
30 s auto-swim: peak jolt 711°/s² on one swing (37 608 before) and 1 256°/s² swimming (47 520), peak rate ~155°/s, no
throw at strokes of 30–150° under either rule. The artifact (https://claude.ai/artifact/VZYFLzf9hhq4i29ybSAxGj) is
the reference for both rules and the feel.

**Nobody else is moved.** An owned hole is skipped by `BlackHoleVesselPull` for every vessel: a vessel may not move an
opposing vessel (`Docs/ELEMENTAL_ECONOMY.md` §9, LOCKED). Its owner's turn is flown by `StoatSlingExecutor.StepSwing` on
the simulating machine; prisms feel the hole.

**Steering at speed** (2026-12-03, Yash: "the faster the vessels move, the more controlled its orientation should be on
the thumbsticks"). The warp runs the whole flight faster, and the stick's turn with it, so after a slingshot a normal
thumb over-rotated the nose. The pathfinder now holds the stick's turn rate to what it is at cruise
(`StoatSlingMath.SteerScale`, `steerSteadiness` 1): you still fly faster, the curve opens with the speed, and you stop
overshooting. The swing's own turn is not affected. It is a person's thumb feel only, like the human-only "no nose lag":
an AI's stick is exact, and steadied it flew Slingshot's corners far worse (`stoat_orbit_sim.py --swing`), so an AI keeps
the warped turn.

**The swing reticle** (Yash, 2026-12-03, design E "Fan in the lattice"; the 2026-11-22 drawings stay deleted): for the
pilot flying the hull on this machine only (`IsLocalHumanPilot`; an AI seat, a remote peer or a spectator builds
nothing), a faded space-time lattice round each hole (two grid discs pinched toward it, brightest where your path passes
nearest), the path the swing will fly from where you are with both triggers where they are
(`StoatSlingMath.PredictSwing`, the executor's own loop flown forward) with an exit ray and an arrowhead, and while a
trigger moves, a fan of the exits that trigger offers. Lit, faceted tubes in the pilot's domain signal colour from the worn
colour set, drawn by `StoatSwingReticlePass` after the black-hole lens so the lens never bends or doubles it. Every look
number is `StoatSwingReticleConfig.asset`'s; empty its material and nothing is drawn.

**The autopilot swings** (`StoatSlingExecutor.AutopilotSwing`, the only autopilot): it presses toward a turn it wants (or
for the warp on a long leg) and holds the trigger while its hole is up; it is let go once it faces its target. With
`aiWarpPressesPair` on (off today) a press for the warp alone lays both holes and it flies between them. Every edge goes
through the replicated press path. Never assume an AI can use a human's input.

**Networking.** Press and release replicate per side, so every peer lays and collapses its own copy of each hole from
the replicated edges; the squeeze does not, and the reticle is local to the pilot's machine.

## 2. The numbers (`StoatSlingConfigSO`, asset `_SO_Assets/VesselActions/Stoat/StoatSlingConfig.asset`)

| Field | Ships as | What it is |
|---|---|---|
| `holdRampSeconds` | **1** | seconds of hold that count as a full squeeze on a device with no analog trigger |
| `autopilotHold01` | 1 (Slingshot's copy 0.012) | the AI's squeeze (only the optional second push reads it) |
| `loneAhead` / `loneSide` | 100 / 20 u | where ONE trigger's lone turn hole is laid (Yash, 2026-12-05) |
| `pairWindowSeconds` | 0.1 s | the second trigger inside this (the first still held) makes the pair (Yash, 2026-12-05; 0.5 s on the first page) |
| `swingLayCooldown` | Charge 0.3 s → 0.1 s at 10, floor 0.05 | CHARGE is the spawn rate: the least time between two holes; the pair's second never waits (Yash, 2026-12-05) |
| `swingAhead` / `swingSide` | 120 / 60 u | where the PAIR's holes are laid (the only holes laid there since 2026-12-05; 20 % closer on 2026-12-05, Yash: "spawning way far"; 150 / 75 before, side 35 u before 2026-12-04) |
| `swingHorizon` / `poleGM` | 0.8 u / 20 000 | its size and its pull on prisms at rest |
| `holePull` | Mass ×1 → ×3 at 10, floor 0.5 | MASS, the heavier hole (2026-12-04): a multiplier on `poleGM`, read at the press from the replicated level. Its pull reaches 184 u at rest and 317 u at ×3; it moves no vessel (an owned hole pulls none, and the turn ω = v / d has no GM) |
| `prismsPerFeedLevel`, `feedElement`, `feedOwnDomain` | 10, Mass, off | THE FEED (2026-12-04, confirmed 2026-12-10): every 10 rival or neutral prisms the placed holes swallow is one whole Mass petal (`BlackHole.RivalCapturedCount`, granted on the simulating machine; `STOAT_DIPOLE.md` §1b). Your own trail feeds nothing. 0 is off |
| `stoneEnabled`, `stoneMinSwallowed` | on, 3 | THE STONE (2026-12-10, `Docs/Stoat/MASS_PLAN.md`): a hole that fed on 3 prisms or more leaves ONE shielded prism of your domain where it was, when its 0.25 s fade ends (`StoatStone.Lay`). Fewer leaves nothing |
| `superStoneScale` | 0.4 | a SUPER-shielded stone (Mass 5, and the omni crystal's prism) is this x the size the stone rule gives: x1.21 at Mass 5, x1.82 at Mass 10 (Yash, 2026-12-12; 1 before). A shielded stone is not scaled |
| `stoneScaleAtZero`, `stoneScalePerPetal`, `stoneScaleMin` / `stoneScaleMax` | 1.5, 0.305, 1 / 5.6 | the stone's size x the trail prism, linear in your Mass petals when the hole dies: x1.5 at Mass 0, x4.55 at Mass 10 (the growth and the most cut to 70% on 2026-12-10, Yash: 0.5, 8 and x6.5 before) (`StoatSlingMath.StoneScale`, the replicated count, so every peer lays the same stone) |
| `stoneLifetime` | 0 | 0 = the stone lives as a trail prism does |

**The trail (Caleb, 2026-12-14): ONE rail.** A one-thumb flyer lays a single trail. `VesselPrismController`: `Gap 0` / `MinimumGap 0` (was 18.5, two rails), `BaseScale.x 1.5` (was 20; the single-rail lay halves x, so each prism stays 0.75 x 0.75 x 5.5), `initialWavelength 9` (was 7; the Squirrel's spacing). The stone keeps its size: it no longer reads `TrailBaseScale` but its own `stoneBaseScale` (20 x 0.75 x 5.5, the old two-rail slab) on `StoatSlingConfig`, so the stone sizes Yash is resizing are the ones that were flagged as too big.
| `swingReach` × `orbitReach` | 100 u × (Space ×1 → ×1.4) | where the swing starts — Space is reach (55 u before 2026-12-04) |
| `swingCatchDegrees` | 90° | the swing starts once the hole is level with you, so the hole is the centre of the turn (2026-12-03; was 40°) |
| `swingMinDegrees` / `swingMaxDegrees` | 15° / 180° | the trigger's range: a touch .. all the way in (2026-12-03; the stick's 15° / 90° before) |
| `swingDegreesPerSecond` | 180°/s | the fastest the swing turns you; holes 75 u out at ~188 u/s turn ~145°/s, under it, so the hole stays the centre with room for the hold (2026-12-04; 360°/s on 2026-12-03, 150°/s before) |
| `swimRule` | Both pull (2026-12-05; Hand-over before) | what a swimming stroke's catch does to the old hole: Hand-over collapses it, Both pull keeps it pulling as a pair |
| `swimLeanDegrees` / `swimMirrorReachShare` | 20° / 0.9 | the stroke hole: the mirror leaned this far toward the nose (never past it), no further than this share of the reach |
| `swingEaseSeconds` | 0.2 s | the turn eases in and out over this (exponential; 0 = the instant turn before 2026-12-04) |
| `swingHoldGain` | 3 | holds the eased hull on the circle: a hole behind 90° pulls harder, one ahead softer (0.25 × .. 3 ×) |
| `swingSeconds` | 4 s | the longest a hole stays up with its trigger held and nobody swinging round it |
| `swingReleaseSeconds` | 0.35 s | a hole collapses this long after its trigger is let go |
| `pairSpeedBonus` | 0.25 | between two holes: the flight clock's extra over the swing's warp, × the share of their pull that cancels |
| `pairFlingShare` | 0.3 | between two holes: the throw's clock over a single swing's, × the pull that cancelled, never past `speedCapShare` 1.6 |
| `pairStraighten` / `pairFullBalance` / `pairPresenceReach` | 0.9 / 0.5 / 2 | the pair straightens the pass: with both holes up and within 2 × their reach, the turn is cut by up to 90%, in full once the weaker would pull at least half as hard as the stronger, fading smoothly to none beside one hole |
| `pairTriggerMargin` | 0.2 | two squeezes this close count as even (the pass flies straight); past it the harder trigger bends the pair its way |
| `reticle` | `StoatSwingReticleConfig` | the swing reticle's look (material, fades, the forecast's step and length, path, fan, lattice) |
| `swingKickShare` | **0** | the share of the second push (squeeze × Mass's `launchPower`, under `speedCapShare` / `warpKickCapCruise`) |
| `swingCorrectCut` / `swingCorrectAdd` | 1 / 0.15 (cut 0.3 until later on 2026-12-12: a held full counter-push now lets go at once) | THE LEFT STICK CORRECTS A SWING (Yash, 2026-12-12): a full push against the swing's turn takes 30 % of the hole's turn away (it lets go sooner; with the stick's own turn about half the turn is gone), a full push with it adds 15 %. A person's swing only |
| `swingCorrectReferenceRate` / `swingCorrectRateCut` | 100 / 0.5 | THE CORRECTION FOLLOWS THE TURN SPEED (Yash, 2026-12-12): the correction's times are for a swing turning 100 degrees a second and are shorter in a faster swing, longer in a slower one, so a counter-push stops the hull within the same angle (about 17 to 19 degrees) at any turn rate; a full counter-push also takes half the swing's own turn rate away at once |
| `swingCorrectTailCut` | 0.6 | after the throw the turn dies away over `swingEaseSeconds`; a full counter-push takes 60 % of that time away (0.2 -> 0.08 s) |
| `swingCorrectEaseSeconds`, `swingCorrectDeadZone`, `swingCorrectCurve` | 0.12, 0.1, 0.45 (0.18 and 0.6 at first) | the correction follows the stick over 0.18 s (a jab never ends a swing in a frame); a push under 0.1 corrects nothing; the curve gives a half push about 40 % of the correction |
| `straightPassBonus` | 0.72 (0.3 until 2026-12-12, then 0.56 the same morning) | the straight slingshot: flying at a hole aimed straight, the hull speeds up to 72 % more than the laid hole's warp by the time it reaches it (67 -> 116 u/s, now faster than a turning swing's 106, which Yash accepts) and keeps that as momentum; scaled by how straight the hole was aimed, none at full tilt or for an AI (Yash, 2026-12-10) |
| `chaseCamera` (executor field) | `StoatChaseCameraConfig` | the chase camera's three distances (`CONTROLS_PLAN.md` decision 18): pulled back up to x1.9 through a 150 degree swing (x1.52 at 90), pushed in on the straight slingshot (+20 degrees of view, x0.82), eased 0.3 s out and 0.9 s back; local player's own camera only |
| `catchWarpShare` / `pressWarpShare` / `orbitSpeedBonus` / `momentumSeconds` | 0.8 (1.15 before 2026-12-10) / 0.5 / 0.15 / 6 s | the warp: its share of the boost, before the swing, the bonus while swinging, the momentum's fade |
| `timeUpgradeChains` | on | TIME 5, Chain (2026-12-04): a swing that starts while the last throw is still fading gets that throw back, holds it through the swing, and throws at the larger of its own throw and the kept one (`StoatSlingMath.ChainFlingClock`); its own throw is read from the pathfinder's `SwingClock`, without the kept speed, so linked swings never stack |
| `rippleSeparation` | 90 u | what the Charge ripple a collapsing hole throws reads |
| `flickTurnMax` / `flickTravelRate` / `flickEaseSeconds` | 1.5 / 5 a second / 0.15 s | flick turn: a fast thumb turns up to 1.5 × the stick's rate, a slow one the plain rate; a person's thumb only (Yash, 2026-12-05) |
| `swingSteerGain` | 1.25 | while a hole swings you the sticks turn this many times as fast, to aim the exit (Yash, 2026-12-05) |
| `steerSteadiness` / `steerFloor` | 1 / 0.3 | steering at speed: the stick keeps clock^-steadiness of its turn rate (1 = as many degrees a second at any warp as at cruise), never under the floor |
| `aiSlingMinTurnDegrees` / `aiSlingIntervalSeconds` / `aiSlingMinDistance` / `aiWarpMinDistance` / `aiSwingFaceDegrees` / `aiWarpPressesPair` | 20° / 0.941 s / 123 u / 0 / 8° / off | the autopilot (Slingshot flies its trained copy, `Resources/AIBoostPolicies/StoatSlingConfig_Slingshot.asset`) |
| `holdStartEvent`, `swingStartEvent`, `swingFlingEvent` | listed placeholders | FMOD slots |

Pure arithmetic in `StoatSlingMath` (`Hold01`, `Peak`, `AutopilotPress`, `SlingBoost`, `CappedKick`, `WarpCappedKick`,
`MomentumWarp`, `AccretionBonus`, `SwingHole`, `SwingStarts`, `SwingAxis`, `SwingTriggerDegrees`, `SwingRate`,
`SwingAiLetsGo`, `OnSwingSide`; the pair: `SwingTriggers`, `PairLean`, `SwingWants`, `SwingStep`, `PulledOut`,
`PassEnds`, `PullScale`, `PairBalance01`,
`PairPullDegrees`, `PresenceBalance01`, `PairStraighten`, `PairCancel01`, `PairClose01`, `PairPush01`, `PairFlingClock`,
`HoleCollapses`; swimming and the feel: `Strokes`, `StrokeHole`, `StrokeCatch`, `StrokeDropsFar`, `EaseTurn`, `EaseTail`,
`HoldCircle`, `Settled`; the reticle's forecast: `PredictSwing`), held by `StoatSlingTests`.

## 2.1 The hull — `Stoat.fbx`, a model (2026-10-18; the procedural placeholder is kept until it is accepted)

The hull is **`Assets/_Models/Vessel Models/Stoat.fbx`**, built headlessly with Blender-as-a-module from
**`Tools/Build/vessel_model/specs/stoat.py`** (`/vessel-model`, the new-hull path the Butterfly opened). It replaced the
procedural placeholder (`StoatHullForm` + `StoatHullBuilder`: five diamond plates, a wedge head, a four-plate tail with a
crystal, four strut legs, two slots, flat-shaded), which the owner judged "terrible even as placeholders" (2026-10-17).
It is a **spaceship inspired by a stoat**, not the animal: read from the chase camera (`StoatCameraSettingsSO`
followOffset (0, 6.5, -21), 68 degrees; the root's 0.8 scale makes the 8-unit hull 6.4 world units, ~45 px wide at
1080p, its back toward the pilot) as a long, low, sinuous interceptor.

| Clade | On the ship | Bone |
|---|---|---|
| body | five overlapping armour segments (a chine at the waterline, a raised collar at each back edge) over a dark spine core that shows between them when the lope arches the spine; a sunken domain panel either side of the dark ridge, a domain trim line on each flank and across each collar | `plate.0`, `plate.1`, `hull` (the core plate), `plate.3`, `plate.4` |
| dorsal ridge | three swept emitter fins on plates 0 / 2 / 4, domain-coloured | their plates |
| head and eyes | a pointed prow; the eyes are a split sensor visor (Window glass) sunk either side of the ridge | `nose` |
| ears | two small swept sensor fins, domain-tipped | `nose` |
| haunches | twin engine nacelles, lime mouths and side vents, a domain band; the mouths sit where the prefab's two `VesselJet`s are (Unity (+-0.3, -0.05, -2.15) under `StoatHull`) | `plate.4` |
| legs | four landing struts ending in manoeuvring-thruster pods (Engine nozzles) | `leg.1.L/R` (under plate 1), `leg.2.L/R` (under plate 3) |
| tail | a four-segment dark boom of shingled collars | `tail`, `tail.2`, `tail.3`, `tail.4` |
| black tail tip | a faceted DOMAIN-coloured beacon spike behind a dark collar: the stoat's dark tip, in the domain colour so the domain reads from behind | `tail.5` |

**Contract** (the fleet convention for a new vessel, `FLEET_CONVENTION.md` sections 1-4):

| | |
|---|---|
| file / preset | `Stoat.fbx` (guid `0ef0b84d93774ac39ddc699c59d0821a`), `zup`: nose -Y, up +Z, the pilot's left +X in Blender; in Unity nose +Z |
| nodes | mesh `mesh`, armature `rig`, root bone `hull` |
| bones | 15, every one a child of `hull`, each head at the placeholder's part pivot: plates at Unity z 1.6 / 0.8 / 0 / -0.8 / -1.6, `nose` at the neck (0, 0, 2.0), `tail` .. `tail.4` at (0, 0.065, -2.0 - 0.525 j), `tail.5` at (0, 0.065, -4.1), the legs at the hips (+-0.55 r, -0.55 r) under plates 1 and 3 |
| size | Blender frame x +-0.447, y -3.168 .. 4.82 (nose to beacon tip), z -0.665 .. 0.769: 7.99 long, 0.89 wide, 1.43 tall - the placeholder's 7.96 / 0.90 / 1.48 within 4% (the 1.2 x 1.4 x 7 hit box, the jets and the camera were tuned to it) |
| slots | 0 `Domain`, 1 `Body`, 2 `Window`, 3 `Engine`; the `.meta` remaps all four by name to the fleet's four materials |
| morphs | `Charge` 7.5% of the 8.16 diagonal (the emitter fins grow into tall swept blades, the beacon swells, the visor bulges), `Mass` 4.5% (plates, prow, nacelles and core fatten about the spine, the boom less), `Space` 10.5% (the body draws out x1.12, the boom x1.22, the prow reaches), `Time` 5.3% (the struts lengthen and rake back, the sensor fins prick up and sweep, the prow sharpens) - the placeholder's meanings |
| takes | none drive it; four documentation poses for the sheet and the studio, each with `pose_expect`: `arch`, `land`, `turnright`, `turnleft` (StoatAnimation's lope and turn at their extremes) |
| budget | 10,324 tris, 5,218 verts, UVs, no n-gons, nothing floating (every part overlaps the part it hangs from) |
| sheet | `Docs/VesselModels/sheets/stoat_after.jpg` |

**Integration is by NAME** (an FBX's sub-object fileIDs cannot be computed offline). `author_stoat_assets.py` stage 2
now authors `StoatHull` as a bare Transform holding the two jets and the model (a nested PrefabInstance at identity);
the MeshFilter / MeshRenderer / `StoatHullBuilder` are gone from the prefab. `StoatAnimation` resolves the bones under
its `hullVisual` (the `StoatHull` transform; the placeholder's part names still resolve, and a prefab that still
carries `StoatHullBuilder` is driven exactly as before), finds the `SkinnedMeshRenderer` (`updateWhenOffscreen`, since
the lope lifts the hull 1.6 u), and poses every bone from its REST in the hull transform's frame, so the lope, the
turn bend and the tail swing are the placeholder's, unchanged. The element morphs are now blend shapes the base
`VesselAnimation` drives by name; the builder's `IProceduralElementMorphSource` path runs only while a builder is
present. The spaghettification (`BlackHoleWarp.VesselLogStretch`) and the lope still scale / lift / pitch the
`StoatHull` transform, which now carries the model; `WarpFieldVesselScaler` still scales the root.
`VesselCustomization` paints `StoatHull`, which it resolves to the model's skinned renderer, and replaces
`GreenAccentVesselMaterial` (the Domain slot) by identity.

**Kept until the owner accepts the model:** `StoatHullForm.cs`, `StoatHullBuilder.cs`, `StoatHullTests`,
`Tools/Build/stoat_hull_harness/`. The card images are rendered from the MODEL by
`Tools/Build/vessel_model/render_cards.py Stoat` (`render_stoat_card_icon.py`, which drew the placeholder, was retired
2026-10-18). To go back, restore the stage-2 hull block of `author_stoat_assets.py` from git and rerun it.

## 2.2 The bounding lope — body-only (`StoatLopeMath` + `StoatAnimation`)

The user's tuning: amplitude 1.00 (→ 1.6 u at the body's scale), rate 0.66 (one bound every 1.5 s),
arch 0.45, stretch 0.20, speed link 0. **Body-only**: the drawn hull rises nose-up, arches long at
the top, lands nose-down, bunched, legs reaching — while the vessel's transform, flight path and
prism trail stay straight, so aim and the wake are steady. `StoatAnimation` replaced the Squirrel
clone's `MantaAnimationContoller` on the same component (so `VesselStatus`'s reference holds); it
writes transforms only (hull lift/pitch/stretch, plate arch and tilt, head nod/turn, tail lift and
swing out of a turn, leg reach) - on the model, the bones of §2.1, posed from their rest in the hull's frame -
and the element morphs write vertices only (the model's blend shapes; the builder's on the placeholder). The stick bends the spine into a
turn (12°), turns the head (18°) and swings the tail out (28°). Poses are written directly, not
through the base class's lerp (the Butterfly lesson: it eats a slow periodic motion).


## 3. The parts

| File | Role |
|---|---|
| `Data Containers/StoatSlingConfigSO.cs` | the numbers above |
| `Data Containers/StoatSlingActionSO.cs` | one asset per trigger (`side`), shared and stateless: press → `BeginHold`, release → `Release` |
| `Executors/StoatSlingExecutor.cs` | the per-vessel state: the two squeezes, a hole per trigger, the swing; lays a hole on press, flies the swing, lets go, collapses it; the swing's autopilot |
| `StoatSlingMath.cs` | the pure maths |
| `Executors/StoatPathfinderExecutor.cs` | the flight clock's warp (the swing's speed-up); it draws nothing |
| `StoatSwingReticle.cs`, `StoatSwingReticlePass.cs`, `Data Containers/StoatSwingReticleConfigSO.cs` | the swing reticle (§1): built for the local pilot by the sling executor, drawn after the black-hole lens; its look in `_SO_Assets/VesselActions/Stoat/StoatSwingReticleConfig.asset`, its shader `_Graphics/Materials/Graphs/StoatSwingReticle.shader` |
| `_SO_Assets/VesselActions/Stoat/` | `StoatSlingConfig`, `StoatSlingLeftAction` (side 0), `StoatSlingRightAction` (side 1), `StoatHoldAction` (stationaryMode 1 = Sparrow), `StoatDipoleConfig` (the warp), `StoatRippleConfig`, `StoatModeAction` |
| `Resources/ElementalAbilityMaps/Stoat.asset` | Space = Catch Orbit (the swing), Time = Timed Slingshot (the warp; Time 5 Chain), Charge = Ripple, Mass = Heavy Hole (`STOAT_DIPOLE.md` §5) |
| `_Prefabs/Spacevessels/Stoat.prefab` | authored by `Tools/Build/author_stoat_assets.py`: cloned once from `Squirrel.prefab` (§4), its own vessel since stage 6 |
| `Assets/_Models/Vessel Models/Stoat.fbx`, `Tools/Build/vessel_model/specs/stoat.py` | the hull model and the spec that builds it (§2.1); `build.py stoat --check` is its drift gate |
| `StoatHullForm.cs`, `StoatHullBuilder.cs` (Vessel/) | the procedural placeholder (pure geometry + morphs, and the emitter), off the prefab since 2026-10-18 and kept until the model is accepted |
| `StoatLopeMath.cs`, `StoatAnimation.cs` (Animation/) | the lope (pure) and the puppetry + morph plumbing (§2.2) |
| `Tools/Build/stoat_hull_harness/` | compiles and RUNS the placeholder hull form offline; `--obj` exports it |
| `Tools/Build/author_stoat_assets.py` | the generator + `--check` + `--self-test`; stage 2 authors the hull and the animation swap, stage 6 the own-vessel pass |
| `Tools/Build/stoat_orbit_sim.py` | the offline model of every Stoat kit; `--swing` is the one that ships |
| `Docs/Studios/StoatFlightStudio.html` | the web studio (`Docs/Studios/README.md`; live copy: https://claude.ai/artifact/Busc3KW6DmVzbsiA2qxoHc). It still flies the old field trajectory and catch sling; its 34 deleted keys are marked `lab` |

**Why the hold is sampled per frame — and why the PEAK counts.** The release edge is raised when the trigger drops back
below the deadzone (0.05), so it reads ~0 by the time `Release` runs, and a let-go trigger sweeps back down through
several frames before it. `StoatSlingMath.Peak` keeps the deepest sample (`StoatSlingTests.Peak_KeepsTheDeepestSqueezeThroughTheLetGo`).

**One hole per trigger, two per Stoat at most.** A press collapses THIS hull's previous hole on the SAME side first (never
the other side's, never another hull's), so a pilot can chain swings without exhausting `BlackHoleConfig.maxBlackHoles`
(16). Each press needs one free slot, so a pair needs two. A refused press (no room) is a verbose log on the
`BlackHole` channel, not an error.

## 4. The prefab — what the generator changed and what it kept

`Stoat.prefab` is `Squirrel.prefab` with exactly these edits (the whole diff is the generator's
`build_clone`; `--check` re-asserts every one of them on the SHIPPED file):

- root GameObject `m_Name` and `VesselStatus._name` → Stoat; `vesselType: 15` (the prefab's ADDRESS
  in the container — `check_vessel_prefab_container.py`).
- **A fresh Netcode identity.** A disk copy keeps the donor's `GlobalObjectIdHash`, and Netcode keys
  its prefab table on that number alone, so the Squirrel or the Stoat would silently never spawn
  (`Tools/Build/check_network_prefab_hashes.py`, ported from the Gibbon branch, which hit this). The
  generator computes the hash the way `NetworkObject.OnValidate` does — XXHash32 of
  `GlobalObjectId_V1-1-<guid>-<fileID>-0` — and proves it by reproducing the Squirrel's own
  `2256742461` from its guid; the editor regenerates the same number, so opening the prefab changes
  nothing. `InScenePlacedSourceGlobalObjectIdHash` is 0.
- Gamepad bindings: 2 → `StoatSlingLeftAction`, 1 → `StoatSlingRightAction`, 6 → `StoatHoldAction` (nothing on B).
  Keyboard, dual-mouse and mouse-keyboard share the gamepad map (`R_VesselActionHandler`: Left/Right
  Shift are the triggers). ~~**Touch overrides are cleared** — there is no touch design yet, so a touch
  Stoat has no abilities (the Gibbon's call, same reason).~~ Superseded 2026-10-21: the touch overrides carry the
  same four entries (§4a).
- The Squirrel's `DriftActionSO`s are NOT bound, so the transformer's `singleTriggerDrift: 1` is
  inert: `ApplyAnalogDrift` acts only after a drift action's `BeginDrift`, which nothing calls.
- `StoatSlingExecutor` (config wired) and `ToggleTranslationModeActionExecutor` (the hull's own
  `VesselPrismController`, no seed assembler, the fleet's `stationaryModeChanged` and
  `OnMiniGameTurnEnd` channels — the guids the Sparrow carries, `check_vessel_shared_channels.py`)
  added on the `ShipActions` object and in `ActionExecutorRegistry._executors`.
- **`SO_Class_Stoat`** (stage 3; Class 15, owned from the start, the Squirrel's icons as
  placeholders) in `SO_Classlist_All` and `SO_Classlist_Classes` — what a card's Vessels list and
  the hangar name a hull by (CONTRACT.md §1.9); `arcade_mode_lib.VESSELS` knows it.
- Registered in `Vessel Prefab Container.asset` and `DefaultNetworkPrefabs.asset`;
  `ToyVesselRoster.Default` lists it; `EnumIntegrityTests` locks 15 (the Thresher took 14) and the
  count, 17 (it had not been bumped for the Butterfly).

**No longer kept (stage 6, 2026-10-13).** The prototype debt this paragraph listed — the Squirrel's hidden model and
its ~4 u hit box, its HUD variant and icons, its tube and drift-trail executors, its camera settings, its telemetry, its
containers — is gone. The Stoat has its own hit box sized to its hull (`StoatBody` / `StoatHitbox`), two jets on its
hips, `StoatHUDVariant`, `StoatCameraSettingsSO` (the same chase, clean keys: the studio's chase camera since
2026-10-10, `STOAT_DIPOLE.md` §3a; far clip 12000, `check_vessel_camera_farclip.py`), `Stoat*ImpactorDataContainer`
(no Squirrel element gates), `StoatAIBoostPolicy` and `DefaultVesselTelemetry`. The full list is the generator's
docstring and `check_stage6`. **The clone is a spent one-shot once committed**:
`author_stoat_assets.py` clones only while `Stoat.prefab` is absent and otherwise stands down and
validates the shipped file, so Squirrel drift can never silently re-author the Stoat.

## 4a. On a phone (2026-10-21)

**2026-12-10:** one sling disc. The RT disc aims while held (drag moves the reticle) and places the hole on its lift;
the LT disc and the `LeftStickAction` binding went with the left trigger (the neck latch adds its own). The rest of
this section predates that.

**The decision.** Garrett, 2026-10-21: "The stoat should join the mobile fleet."

**The bindings.** `Stoat.prefab` `_touchActionOverrides` = the gamepad overrides, entry for entry, the same assets:

| Input (`InputEvents`) | Actions (same guids as the pad's) |
|---|---|
| `LeftStickAction` (2) | `StoatSlingLeftAction` (`5c382e0d…`) |
| `RightStickAction` (1) | `StoatSlingRightAction` (`012d65ba…`) |
| `Button1Action` (6) | `StoatHoldAction` (`9b50ea11…`) |

Owned by `Tools/Build/author_stoat_assets.py` (`bindings()`, `--check`);
`StoatSlingTests.Prefab_BindsEachTriggerToItsOrbit_XToTheHold_AndNothingToB` asserts the touch block equals the pad block.

**The squeeze on glass.** There is no trigger depth on a phone, so `StoatSlingMath.Hold01` ramps by HOLD TIME over
`holdRampSeconds` (1 s), as on keys. The squeeze only sizes the optional second push, which ships off.

**A held button is the pad's trigger.** The card (`AbilityCardPress`) and the extra button (`TouchButtonView`) raise the
same events on finger down / up, through the same handler and the same replicated path. A hidden HUD or a vessel swap
releases a held card (`AbilityCardPress.OnDisable`).

**The autopilot.** On a handheld every `InputController` reports `Touch`, the AI's included, so an AI Stoat on a phone
resolves its presses against the touch overrides: the same assets, the same swing. `ResolveBoundInput` reads every map.

**Prototype, 2026-11-02 (Yash; NEEDS GARRETT'S SIGN-OFF): ThumbLifts.** Lifting the RIGHT thumb raises `LeftStickAction`
while the left thumb flies; lifting the LEFT thumb raises `RightStickAction`. Hold is the one extra disc, and the Mass
card is display-only.

## 5. Proof

2026-11-21: Assembly-CSharp and Assembly-CSharp-Editor compile with Unity's Roslyn (0 errors);
`author_stoat_assets.py --check` and `--self-test` (with a negative control for the deleted dipole executor coming back
and for Time 5's Foresight coming back); `studio_to_unity.py --check` (Stoat: 25 mapped, 0 drift);
`StoatSlingTests.EveryStoatAI_FliesTheSwing_NoOtherSlingshotPathIsLeft` and
`NoStoatDrawsAPathOrARing_ForAnyPilot` (2026-11-22). The EditMode run and the hand test: `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## 6. Design status

**Today's kit (the swing, 2026-11-11; one slingshot 2026-11-19; the only slingshot 2026-11-21):** Space = the swing (map
label Catch Orbit; reach ×1 → ×1.4; L5 Accretion — stolen prisms +4% ripple reach each, to +40%), Time = the warp (map
label Timed Slingshot; L5 Chain since 2026-12-04: a linked swing keeps the last throw's speed, never more than one swing
gives), Charge = Ripple (L5 Siphon), Mass = Heavy Hole (the swing hole's pull on prisms ×1 → ×3, 2026-12-04; it still
powers the second push ×1 → ×2.5, shipped off; since 2026-12-10 the hole feeds Mass and leaves a stone, and L5 is Neutron Star, the super-shielded stone, which replaced Armoured Wake), omni = Fulmen. Yash chose both from the 2026-12-01
audit (`Docs/Reports/STOAT_STATUS_2026-12-01.md` §3 item 4) after the preview
https://claude.ai/artifact/6mLfE6CxHLtUFyVuc7r2AD. The decisions' wording is in `Docs/ElementalAbilitySystem/FLEET_MAPS.md` ▸ Stoat.

## 7. Not yet

The hole's network replication (a peer lays its OWN copy of the hole at the replicated pose; the two copies are not one
object); an analog squeeze on a phone; FMOD events beyond the listed placeholders.
