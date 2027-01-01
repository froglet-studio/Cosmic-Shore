# Grizzly — Trigger Bombs (LT + RT)

Each trigger owns **one bomb**, and has two gestures (plant and pop, 2026-12-30):

- **Tap** (a pull let go inside 0.2 s): the bomb is **planted**, already frozen, 6 u ahead of the muzzle. Fly over
  it and **pull again to pop it** behind you.
- **Hold, then let go**: the bomb is **thrown** down range, as before. Pull again to **freeze** it where it is; let
  go to **detonate** it. How hard you squeeze is the bomb: the peak pressure of the firing pull sets the **ammo
  spent** and the **size** of both the bomb and its blast. (A planted bomb is always a full bomb.)

A Grizzly inside its own blast is **thrown away from the bomb**; while **Rushing** it is thrown **along its nose**
instead. A pop that throws you forward with the bomb within 15 u is a **clean pop** and gives 0.2 powder back.
**Only the trigger detonates a bomb** — never a clock, never a contact. A thrown bomb **cruises** — constant
velocity, no drag, no range limit — until the trigger freezes it **or it touches another vessel**, which freezes
it too.

History, all at the design owner's request after playtests:

- **2026-10-02 → 10-08 — the bomb pump.** Blasts kicked you along the nose; they never launched
  you, because they were spawned with `AffectSelfOverride = false` and the cannon's self-launch
  effect only reaches a shooter its blast is allowed to hit.
- **2026-10-08 — trigger bombs:** *"two different explosives each controlled by the two triggers…
  the amount I press… should control the amount of ammo used and the size of the explosion… visible
  and travel at decent speed — faster than the vessel but not too fast to track. Pulling the
  trigger again should freeze it in place. Letting go… should detonate. This explosion should
  launch the Grizzly."*
- **2026-10-08 — the second pass:** *"the bombs should launch you away from the bomb and make the
  bomb look good… smaller before it explodes but bigger explosion."*
- **2026-10-08 — the third pass:** *"the bombs should launch the grizzly 3x more. the bombs should
  not detonate with time or on impact. they can cause prisms to become lit as they pass through so
  it doesn't look like a clip. but bombs should only detonate when the trigger tells them to. make
  both bombs the danger color, but shift the colors a bit so they look different."*
- **2026-10-08 — the fourth pass:** *"the bombs are stopping due to a friction of some sort. they
  should continue with constant velocity and no limitations on distance until frozen by use of the
  trigger or hitting another vessel. make the bomb look better too."* (Asked about "the rhino's
  bombs" — the trigger bombs are the Grizzly's; no other hull carries them.) The "friction" was the
  projectile's `cos(πt / 2T)` ease-out, which every round in the fleet flies; the bomb now opts out
  of it (`Projectile.Cruises`).
- **2026-10-16 — the fifth pass:** *"the bombs are going a little too fast and I want the explosions
  to push the ship in whatever direction its heading, also the X/square controller button is still
  firing the old bombs. Also the left bumper is supposed to change weapons… charging a new bomb to
  fire shouldn't slow the ship down, it's supposed to maintain momentum so the player can enter kind
  of a flow state."* Muzzle speed 250 → **180**; the launch is **forward momentum** along the nose
  (`ModifyThrottle`, 2 s ease) instead of a 1 s shove away from the bomb; X no longer fires the
  charged cannon in Explosives mode; **LB** cycles weapons (RB still does too).
- **2026-11-25 — the forward launch declined (Garrett, shipping `grizzly-v3`):** *"we don't want
  bombs to make grizzly go forward. we want grizzly to blow up away from bombs."* The launch is back
  to the 1 s shove **away from the bomb** (below); the 180 u/s muzzle speed and the rest of the
  fifth pass stay.

## The triggers follow the weapon (2026-10-16)

*"for the plasma claw, LT fires a cone forward from the left front of the ship and RT fires a cone
forward from the right front of the ship. Pressure determines the size of the cone, but should
always be its most close range weapon. for the sniper rifle, the left trigger activates the scope,
which changes to a camera on top of the bullet that travels with it as long as it is held. the
right trigger fires the weapon. the cool down keeps it from being too rapid fire. pressure is
irrelevant for this weapon. the bombs will be deactivated while other weapons are active and
players will have to rely on either the B boost or switching back quickly while still holding
momentum."*

`GrizzlyBombActionSO` (one asset per trigger) routes by the active weapon
(`GrizzlyWeaponModeExecutor`, cycled on **LB** / RB / E), captured at the press:

| Weapon | LT | RT |
|---|---|---|
| **Explosives** | left bomb (below) | right bomb (below) |
| **Plasma claw** | claw forward from the **left front** while held | claw forward from the **right front** while held |
| **Sniper** | hold = **scope**; a round fired while held takes the view with it until LT is let go | **fire** (sniper cooldown 3 s, energy 0.5) |

- **Claw:** `GrizzlyFlamethrowerActionSO` — **the fingers ARE the weapon; there is no cone** (2026-10-17: *"get rid
  of the cone completely, allows the claws to do the work"*). Every enemy prism a finger touches catches fire
  (`IgniteAlongClaws`: each finger's links swept with `PrismSpatialIndex.QuerySegment` at `clawBurnRadius` 2, plus
  half the prism's size — the Brittle Star cords' cut, made a burn). Live pressure sets the finger length from
  `minRange` 22 u to `range` 55 u and the spread from `minSpreadFraction` 0.6 of `whipSpreadDegrees` to all of it;
  no analog = full. Claws root `sideOffset` 6 to each side and `noseOffset` 4 ahead, each turned `splayDegrees` 6°
  outward and `tiltUpDegrees` 5° up (2026-10-17: *"tilt them up just a touch please, the overlap from the chase
  camera makes them look a little awkward"*). 55 u is still the Grizzly's shortest reach on purpose.
- **The claw slices, then the fire spreads** (2026-10-17: *"make the plasma claw slice prisms as well as start
  the burn"*): every frame, each enemy prism a finger touches is **sliced** (`Prism.Slice`, the Brittle Star cord's
  cut: along the plane the finger sweeps, debris at `sliceDebrisRestitution` 0.5 of the finger's speed, capped at
  `sliceDebrisSpeedLimit` 200; super-shields refuse, a shield pops first; `slicesPerFrame` 6 per claw), and the
  prisms within `sliceIgniteRadius` 12 of the cut are **set burning** (budget `ignitesPerTick` per claw per tick), so
  the burn still spreads and, with Mass 5, still steals. A sliced prism is gone, so its neighbours carry the fire.
  `sliceEnabled` off restores burn-only. `sliceEvent` (FMOD) ships empty.
- **Claw look: four rigid red whips per side** (2026-10-16: *"the brittlestar has a whip mode that I would
  like to mimic, but have be more rigid and red with four on each side as the plasma claw… we are trying to
  enhance the visuals of it. the cones look a little plain."*). The flat cone is gone
  (`GrizzlyClawConeVisual` deleted); `GrizzlyClawWhips` draws four `BrittleStarCord`s per trigger, the Brittle
  Star's own wave-equation whip (copied verbatim from Garrett's `cece/beautiful-knuth-j3atgk`, same path and
  GUID, so the two branches merge clean), held at `whipRigidity` 0.8 so they lag a turn and shiver but stay
  nearly straight. **A claw** (2026-10-16 / -17: *"the whips come out as an X shape… I want one convergence point and they spread
  out slightly like claws"*): all four fingers root at the one muzzle point and fan FLAT across the hull's width,
  the outer ones only `whipSpreadDegrees` 7° to each side, and every tip hooks down (`whipHook` 0.12 of the
  length, drawn only) like a talon. Two earlier layouts read as an X from the chase camera: roots in a row
  alternating up and down, then fingers spread evenly round the full cone (four rays round a point always read
  as an X or a +). They taper from `whipWidth` 2 to a point, and use the Thresher chain's fresnel tube material in dark red with a red
  rim that dims as the cell empties. Since 2026-10-17 the fingers are also what burns (above); the cone that used to sit under them is gone.
- **Claw energy cells** (2026-10-16: *"give each of them a small energy cell that recharges when
  its not being fired and empties 1.5 times faster for larger flames"*): one cell per claw. A full
  cell lasts `cellSeconds` 3 s at the lightest pull and empties `largeFlameDrainMultiplier` 1.5×
  faster at full pressure. It refills in `cellRechargeSeconds` 2 s from empty, starting
  `cellRechargeDelay` 0.25 s after that claw stops. An empty cell cuts its claw out until you
  pull again with charge in it. The claw's glow **dims as its cell empties**, which is the read for now.
  `GrizzlyFlamethrowerActionExecutor.CellFill(side)` is there for a HUD bar.
- **Release swipes** (2026-11-23: *"make the plasma claw activate with trigger pressure, also deciding the size,
  and make it swipe across on release, so both claws can swipe down and across diagonally"*): the claw still comes
  out the moment the trigger passes its 5% deadzone and live pressure still sizes it. Letting go no longer just
  hides it: `ReleaseSpray` **slashes** it. Same day, second ask: *"I want each claw to be one side of an X when it
  swipes, starting up and going down and across."* So each claw draws **one stroke of an X** along its diagonal
  (`swipeDiagonalDegrees` 45: 0 = straight down, 90 = straight across): for the first `swipeWindupFraction` 0.25 of
  `swipeSeconds` 0.3 s it **rises up and out** to half of `swipeArcDegrees` 90° above where it was held, then
  **slashes down and across** the full 90°, past the centre line. LT runs upper-left to lower-right, RT upper-right
  to lower-left, so releasing both draws the X. Both legs ease out, so the slash is fastest leaving the top. The
  fingers slice and burn the whole way. The swipe is as big as the **hardest pull in the last**
  `swipeSizeMemorySeconds` 0.25 s, because a trigger passes through every lighter pressure on its way out; ease off
  and hold a lighter pull for longer than that and the swipe shrinks to match. Each swipe costs `swipeCellCost` 0.1 of
  the claw's cell, and an empty cell does not swipe. A new pull or a weapon change cancels a swipe; `swipeEnabled` off
  restores release-ends. Pads with no analog trigger, keyboard and mouse swipe at full size; the centred legacy
  spray does not swipe.
- **Sniper zoom on LT** (2026-10-17: *"make the pressure of LT control the zoom distance of the scope"*): while
  the scope is up, LT's pull sets its field of view from `scopeWideFov` 30° (a feather) to `scopeNarrowFov` 5°
  (a full squeeze), eased at `scopeZoomRate` 10/s (`GrizzlySniperShotActionSO`; the executor raises
  `OnScopeFovChanged`, the HUD view sets the PiP camera). No analog trigger = the deepest zoom. RT's pressure
  still means nothing.
- **Sniper:** RT pressure is ignored. The scope is the HUD's **PiP** (picture-in-picture), not the
  main view (design owner, 2026-10-16: "the scope is supposed to be a PiP"). Releasing LT closes
  it, and the round flies on unwatched.
- **Bombs off elsewhere:** leaving Explosives retires every live bomb silently, and the autopilot
  bombs only in Explosives. Speed you carry is the last launch (1 s) or Rush (B).
- **X / Q / middle mouse:** unbound on `Grizzly.prefab`.

## The gesture (per trigger)

| State | Pull | Release |
|---|---|---|
| Idle | **arm** — this pull's peak pressure is the bomb | — |
| Arming | — | inside 0.2 s: **plant** it, frozen, 6 u ahead. Later: **fire** it down range. Either way the ammo is spent here |
| Planted | **pop** it where it sits | — (the tap's own let-go) |
| InFlight (cruising) | **freeze** the bomb in place | — |
| InFlight → **touches another vessel** | (frozen for you, where it touched) | — |
| Frozen | — (idempotent) | **detonate** it where it hangs |

**There is no fuse and no contact detonation.** A bomb flies **through** prisms — lighting them as
it passes (below) — and breaks nothing: its impact container,
`GrizzlyBombProjectileImpactContainer`, has all four effect lists empty, and it is fired with
`stopOnFirstPrismImpact: false`. It **cruises** (`Projectile.Cruises`): the launch velocity, held —
no ease-out, no lifetime, no range limit. Two things stop it:

- **the trigger's next pull** — however far out it has got; and
- **touching another vessel's hull** — any hull but the one that fired it (teammates included,
  since the ask was "another vessel"). `Projectile.VesselStruck` is raised for every hull the bomb's
  swept vessel query finds (`sweptVesselDetection` is on for the bomb, so a hull it crosses between
  fixed steps still counts), the executor ignores its own hull, and `FreezeShot` stops it **at the
  contact point** — `Projectile.Freeze` latches, so the rest of that frame's sweep halts there
  rather than stepping on to the end of the segment. A hull-stopped bomb is Frozen exactly as a
  pulled one is (armed look, AI timer), so **the next pull-and-release on that trigger blows it**.

A bomb is never a contact detonation: hitting a vessel stops it, it does not set it off. So a bomb
you forgot about is still yours: the next pull on that trigger reaches for it rather than firing a
new one. LT and RT are fully independent — two bombs can be cruising, frozen, or going off at once.
It is the charged cannon's lifecycle (`GRIZZLY_CHARGED_CANNON.md`) with **pressure** where the
cannon has **hold time**.

A bomb is retired without a blast only on **turn end**, the executor being **disabled**, or
**re-`Initialize`** — a bomb that can fly forever is exactly the one that could leak, so those
three are the whole of its retirement. An unfrozen bomb flies on until one of them, however far.

- **2026-11-26 — Rush through the blast (the design owner, on the branch `grizzly-v4`, never merged):** *"I want
  the dash to make the ship boost forward through a bomb blast no matter what angle it goes in from it just
  accelerates forward, only when the B boost is activated."* Rebuilt on today's code on 2026-12-30 (below). That
  branch's other half, Space growing the blast, was not carried over: the canon pass of 2026-12-11 gave blast
  width to Charge and throw reach to Space.
- **2026-12-30 — plant and pop (Yash, after flying three options in the Grizzly Bomb Lab,
  `Docs/Studios/GRIZZLY_BOMB_LAB.md`):** a tap plants the bomb at the nose and the next pull pops it; a clean pop
  gives powder back; a held pull still throws the bomb as before. Why: one forward throw took a pull, a release,
  a pull and a release inside a second, and the recorded Grizzly Time pilots held 0.66 to 0.81 of their powder
  because their hands, not the pool, were the limit. Not yet flown in the game by a person.

## Plant and pop (2026-12-30)

| | Rule | Config (`GrizzlyTriggerBombConfig.asset`) |
|---|---|---|
| **Tap** | A pull let go inside the tap time plants the bomb, already frozen, ahead of the muzzle. A longer pull throws it. | `plantTapSeconds` 0.2 (0 = no planting, the old gesture); `plantAheadDistance` 6 |
| **Size** | A planted bomb is at least this size whatever the tap's pressure, because a quick tap rarely reads a full squeeze. It costs what a bomb of that size costs. | `plantSizeFloor` 1 (every plant is a full bomb, 0.35 powder) |
| **Pop** | A planted bomb goes off on the trigger's next **pull** (a thrown, frozen bomb still goes off on the release). | — |
| **Clean pop** | Your own blast throws you forward (within 60 degrees of the nose) with the bomb inside the clean radius: powder back. A smaller bomb gives back the same share of its cost, so a pop always costs something. | `cleanPopRadius` 15; `cleanPopRefund` 0.2; `cleanPopMinForward` 0.5 |
| **Wide Pop (Space level 5)** | While the pilot's Space upgrade is live, a clean pop counts from further away. Nothing else changes: still inside the blast, still thrown forward, the same powder back. Yash's choice, 2026-12-30; it replaces "Safe Detonation", which only ever gated the retired cannon. | `widePopRadius` 25 (against `cleanPopRadius` 15); gate `IsUpgradeActive(Element.Space)` in `GrizzlyTriggerBombExecutor.WidePopActive` |
| **Rush launch** | A blast that catches the hull during a Rush burst, or just after it, throws it along the nose whatever side the bomb is on. | `rushLaunchesForward` on; `rushLaunchGraceSeconds` 0.15 |

What it changes for the pilot: a forward throw is tap, fly over, tap. A full bomb costs 0.35 and a clean pop gives
0.2 back, so a clean pop costs 0.15, which the pool refills in one second: clean pops can follow one another for
as long as the timing holds, where a thrown bomb is one every 2.3 s. A bomb popped while it is still ahead of the
nose throws you back, as before.

**It is a vessel change, so it applies everywhere the Grizzly flies:** Grizzly Time, Grizzly Charge, Standoff, Brood
Rush, Regatta, freestyle and the menu's autopilot. The Grizzly's pace in Regatta and the AI's Grizzly Time laps
were measured on the old gesture and must be measured again (not done: no game run on 2026-12-30).

## The launch — away from the bomb, three times harder

`GrizzlyTriggerBombExecutor.LaunchSelf`, applied at detonation:

- **Direction: from the bomb to you.** Leave a frozen bomb **behind** you and blow it — you are
  thrown forward. Beside you — you are thrown sideways. Ahead of you — it stops you dead and throws
  you back. (Sitting exactly on it, the nose stands in for "away".) The charged cannon still
  launches you along the nose (`VesselImpulseByExplosionEffectSO`); only the trigger bombs push
  away from themselves.
- **Mid-Rush, along the nose.** A blast that catches the hull while a Rush burst is live (or inside 0.15 s of its
  end) throws it along its nose instead, whatever side the bomb is on (`LaunchDirection`, `rushLaunchesForward`).
  Same strength and falloff. Without a Rush the throw stays away from the bomb (Garrett, 2026-11-25).
- **Strength:** the blast's own impulse, `blast scale / ExplosionDuration (1.2 s)`, ×
  `selfLaunchMultiplier` (**11.25** since the 20-80 blast of 2026-11-20: a blast 2.5 times smaller, a multiplier
  2.5 times larger, the same launch; it was 4.5 on the 50-200 blast) — **full at the bomb,
  easing to half at the blast's edge** (`selfLaunchEdgeStrength` 0.5), nothing outside it — over
  `selfLaunchSeconds` (1 s, cosine ease-out).
- **Its own ceiling.** Every shove a vessel takes shares `VesselTransformer`'s **100 u/s**
  velocity ceiling, and a full launch used to sit on it — so tripling the multiplier alone would
  have changed nothing a pilot could feel. The launch now carries its own ceiling,
  `selfLaunchCeiling` **300 u/s** (`ShipVelocityModifier.ceiling`): a live modifier may RAISE the
  shared cap for its own lifetime, never lower it, so every knock-back, Rush and cannon kick the
  Grizzly takes keeps the 100. A full squeeze ridden close hands over 750 u/s at the bomb, sits
  **on the 300 ceiling for its whole second** — 350 u/s with cruise, seven times cruise — and
  carries the hull **~300 u** (`GrizzlyTimeCourse.CarryAfterLaunch`).
- **Reach:** blast radius is half its scale (the AOE sphere's collider radius is 0.5): **40 u**
  for a full bomb, **10 u** for the smallest thrown one.
- **Your own trail is SPARED.** The blast is spawned with `AffectSelfOverride = false`: your own
  domain's mass shields instead of breaking and teammates are untouched, while enemy mass and
  pilots inside it are hit and knocked back radially (the impulse effect's bystander path). The
  launch does not need the blast to hit you, because the executor applies it directly.
- A dug-in Grizzly is blasted out of turret stance (through the controller, so the replicated flag
  stays in sync).
- Applied on the **simulating machine** only (your client, or the server for an AI): the hull's
  transform is what replicates.

## Small before, big after

| Squeeze | Bomb size | Ammo | Bomb (diameter) | Blast (radius) | Launch at the bomb |
|---|---|---|---|---|---|
| tap (≤ 0.1 pressure) | 0 | 0.08 | 2.5 | 50 (25 u) | 187.5 u/s (× the 1.5 → 0.5 ease, capped at 300) |
| half | ~0.5 | ~0.22 | ~3.75 | ~125 (~62 u) | ~469 → ceiling |
| full (≥ 0.95) | 1 | 0.35 | 5 | 200 (100 u) | 750 → ceiling 300 u/s |

Every blast is at least **ten times** its bomb (`TheBombIsSmallAndItsBlastIsHuge`), and a full
squeeze out-blasts the charged cannon's full charge (120).

## The look — `GrizzlyBomb.prefab` + `GrizzlyBombVisual`

The bombs have their own projectile, built from the cannon's round (`GrizzlyShell`) by
`Tools/Build/author_grizzly_bomb_assets.py`, and their own pool, factory and `Gun` on the cannon's
muzzle (the cannon is untouched). It reads as a **sea mine**:

- **Danger colour, two shades.** Both bombs wear the palette's **DANGER** colour
  (`SO_ColorSet.GetDangerSignalColor` — the danger rim, normalised), each turned **0.045** of the
  hue wheel (`sideHueShift`, ~16°) off it in opposite directions: **LT toward crimson-magenta, RT
  toward red-orange** (`GrizzlyTriggerBombConfigSO.BombColor`). Both read as danger; the two read
  as two. `fallbackDangerColor` stands in only when the palette authors no danger colour.
- **Core** — a small dark body with a hot fresnel rim in the bomb's shade, casting no shadow.
- **Spike crown** (`Spikes` child) — twelve cones on the icosahedron's axes, wearing the core's own
  fresnel material and colour. **Half-retracted in flight** (`spikesFlightScale` 0.8 — short horns)
  and **tumbling** (240 °/s about an off-axis spin, so it never reads as a wheel). The mesh is
  generated once at `Awake` and shared by every bomb (`GrizzlyBombVisual.SpikeMesh`), so the prefab
  shows a bare core in the editor. Its normals are **radial**: the core's `SpreadFresnelShader`
  pushes every vertex one world unit along its normal (`_Spread`'s default), and radial normals make
  each spike ride that push with the sphere instead of bloating sideways off it
  (`GrizzlyBombSpikeMeshTests`).
- **Breath** — the core's and spikes' fresnel rim **breathes** at 4/s; each peak flashes toward a
  warm spark colour.
- **Casing ping** (`Shell` child; world-look round R3, 2026-12-09) — twenty prism-cut Space darts (the
  Space petal's kite; they were triangles until Garrett, the same day: "triangles are reserved for mass") on the
  icosahedron's faces, seated between the spikes, born just outside their tips (1.8 bomb radii) and
  racing out to 5.5 while they shrink away, 1.6 times a second: a sonar return that says "live, and
  moving". The plate is `Assets/_Models/LookKit/GrizzlyBombShellKite.asset`; the beats are
  `Tools/Build/look_kit/specs/grizzly_bomb_shell.json`, gated by `look_kit/verify.py`. Each plate is
  the bomb's colour square-on and the core's dark body edge-on (the fleet's facing two-tone, through
  the core's own fresnel material with its push off and its colour pair turned round).
- **Comet** (`Wake` child) — three faceted strands braided round the path (`FacetedWake`, the Orca
  missile's plume tube), their phase fixed to the distance flown, unravelling down the wake; 0.4 s
  long, 1.4× the bomb's diameter wide at the head, tapering to nothing.
- Until R3 the ping was an additive `ring_ADD` billboard, the breath an additive `glow1_ADD` halo
  billboard and the comet a `TrailRenderer` on the Astro League ball's `CosmicShore/BallTrail`
  shader: the audit's third-worst flat offender (8 signals). Every beat was kept.
- **Armed** — the instant it freezes (the trigger, or a hull): the comet ends, the **spikes snap out**
  to full length with an elastic overshoot (`spikesArmedScale` 1.05 over 0.22 s), the casing
  **flashes** (its face +80 %, settling over the same 0.22 s), the rim strobes at 14/s, the tumble
  slows to 45 °/s, and once the ping already out has finished the shell **reverses** — it collapses
  from 4.5 bomb radii onto the bomb (2.3, just outside the armed spikes), its plates growing as they
  close, 3.5 times a second: "this one is about to go".
- **Lit prisms (LIT, `Docs/LIT.md`).** A hot body sliding through solid mass with no reaction reads
  as a clipping bug, so the bomb publishes a LIT volume every frame: a **cylinder** over the stretch
  it covered in the last 0.3 s (`litWakeSeconds`), starting one radius ahead of it, or a **sphere**
  once it is frozen — radius **1.5× the bomb's diameter** (`litRadiusFactor`; a prism is lit when
  its ORIGIN is inside, so the volume must reach past the bomb's skin). Every prism inside is drawn
  lit in the **firing pilot's domain colour** — LIT's rule 3, a light says *whose* force is in that
  mass — not in the bomb's danger shade. Visual only: nothing reads it to decide an outcome.

All colour rides `MaterialPropertyBlock`s on shared materials — no material instances. Pooled
shells are reset on every `Arm`, and the light starts its fade when the shell is disabled.

**Note on size.** The core's fresnel shader inflates it by a world unit all round, so a bomb's
*visible* diameter is its scale **+ 2** (4.5 for a tap, 7 for a full squeeze), not the scale the
table below lists. This predates this pass and is left as shipped; the spikes are built to ride it.

## Ammo

**Ammo** is index 1 on `Grizzly.prefab`'s `ResourceSystem` (Energy stays index 0, the cannon's).
Full pool 1.0, starts full, regenerates **0.15 / s**; about three full squeezes in a burst, then
one every ~2.3 s. A pull the pool cannot pay for in full fires **the biggest bomb it can pay for**;
under 0.08 it fizzles. The HUD shows it as an orange **Ammo** bar above the Energy bar.

## The projectile's flight

Muzzle speed **180 u/s** on top of the hull's own velocity (~240 u/s from a cruising Grizzly), each trigger yawed **3°** off the muzzle (LT left, RT right) — and it
**holds that velocity** (`Projectile.Cruises`): no `cos(πt / 2T)` ease-out (vessel contract rule 34
no longer applies to this round), no lifetime, no range limit. It pulls away from a cruising
Grizzly at ~180 u/s for as long as nobody stops it.

**Why 180 (2026-10-16, two playtests):** 250 was "a little too fast" to track, so it came down to
180. A full blast's reach is 40 u since 2026-11-20, so a bomb frozen a quarter second out is
already clear of it. The first playtest's reasoning, from when it went 90 → 250: at 90 u/s the bomb could never get clear of its own
blast. A full bomb's blast has radius 100, and a bomb fired then frozen within a second sat 30-90
u ahead, so every detonation swallowed the Grizzly. The launch is AWAY from the bomb, so a bomb
still AHEAD of you throws you backwards. On screen that read as "the triggers explode at the
ship". At 250 a bomb frozen half a second out is ~125 u ahead, outside even a full blast, so the
loop the mode is built on works: fire ahead, freeze, fly past it, and release once it is behind
you to be thrown forward. Speed is the dial here and the blast size is left alone, because a small
bomb with a big blast is the design ask. The natural moves: fire and pull to freeze it where you want it, or fire it at a rival —
it stops on their hull — and blow it when you choose.

The gun still asks for a lifetime (`Gun.FireGun`'s `projectileTime`); the executor hands it a
nominal 1 s (`NominalFlightSeconds`) that a cruising round never reads past its first step. The
config's old `projectileTime` (the 3 s "throw") is retired.

## Controls

| Control | Does |
|---|---|
| LT / right mouse / L-Shift | left bomb / left claw / sniper scope |
| RT / left mouse / R-Shift | right bomb / right claw / sniper fire |
| X / Q / middle mouse | nothing (every weapon is on the triggers) |
| Y / F, and LB | cycle weapon (LB raises its own `LeftShoulderAction`, bound only by `Grizzly.prefab`'s gamepad override; RB / E is the Ark payload since 2026-10-27) |
| A / Space, B / R | Dig In, Rush |

Mouse buttons and the shift keys report no analog value, so every desktop bomb is full size.

### On a phone (2026-10-21)

The Grizzly flies the **TotemButtons** scheme (`Tools/Build/author_touch_profiles.py`,
`Resources/TouchControlProfiles.asset`): lifting a thumb raises nothing, any single thumb steers,
and the controls are on screen round the right thumb. The prefab has no touch overrides, so each
button reaches the shared bindings in the table above.

| Button | Raises | Does |
|---|---|---|
| Dig In card / Rush card | `Button1Action` (A) / `Button2Action` (B) | Dig In, Rush |
| Weapon Systems card | `Button4Action` (Y) | cycle weapon |
| Trigger Bombs card | `Button3Action` (X) | nothing: X is unbound (every weapon is on the triggers), so the touch profile shows it as display only |
| **Bomb** buttons, two (held, primary) | `LeftStickAction` (LT) / `RightStickAction` (RT) | the left and right bomb; they follow the weapon like the triggers (claws, scope / fire) |

A bomb button's press and release are the trigger's, so the whole cycle runs from it: press arms,
release fires, the next press freezes the flying bomb, its release detonates. A phone writes no
trigger depth (`Left/RightTriggerAnalog` stay 0), so `ConsumePressure` reads every press as full and
**every phone bomb is full size** — the desktop's rule. When the pool cannot buy a full bomb,
`AffordableSize` shrinks it to what the ammo buys, as it does for a full pull on a pad. A size dialled
by pressure has no phone equivalent.

**2026-12-15, "grizzly has no icons and doesn't work on mobile" (Garrett).** Until this date every card and both
bomb buttons were deaf to touch. The Grizzly was the one hull whose HUD (`GrizzlyHUD`) was itself a root Canvas, and
`AbilityLockupView.Awake` adds its touch `GraphicRaycaster` only together with the nested Canvas it adds to a HUD that
has none - so the Grizzly got neither, and no pointer event reached `AbilityCardPress` or `TouchButtonView`. The safe
area could not wrap it either (`SafeAreaLayer.Wrap` needs a canvas ABOVE the HUD root), and `NormaliseHudRoot`
stretched the canvas itself instead of a HUD inside one. Fixed twice over: `Grizzly.prefab` now carries the HUD under a
`ShipHUDContainer` canvas exactly as `Dolphin.prefab` does (the Canvas and CanvasScaler moved up, unchanged), and the
lockup ensures the raycaster on its own (`VesselHudCanvasTests`). The Space card's art is the trigger bombs now
(`Grizzly_TriggerBombs.png`, the old `Grizzly_ChargedCannon.png` renamed with its guid kept).

## The omni crystal: Resupply (2026-12-15)

An omni crystal fills **Energy** (index 0: the rushes and the dig-in's tank) and **Ammo** (index 1: the bomb rack) to
the top, with the crystal haptic (`GrizzlyEnergyRefillByCrystalEffect`, `GrizzlyAmmoRefillByCrystalEffect`,
`VesselHapticsByCrystalEffect` in `GrizzlyImpactorDataContainer.vesselCrystalEffects`). Before this the list held one
entry pointing at a deleted asset, so a Grizzly's omni crystal did nothing. The omni card shows `Grizzly_Resupply.png`
(a bomb and a plus); the configure window reads "refills its energy and its bombs" (`omniAbilityLabel`).

## Multiplayer

Every peer simulates, as the cannon does: presses and releases are replayed to every peer
(owner → server → all) and each peer fires its own local bomb, sized from
`InputStatus.Left/RightTriggerAnalog` (an owner-written NetworkVariable every peer reads). The
self-launch is applied on the simulating machine only. Since a bomb never ends on its own,
every peer's copy of it lives exactly as long as the replicated trigger says. Known limits: a tap
shorter than one network tick can be sampled smaller on a remote peer than on the owner; and the
**hull stop is per peer** — each peer sweeps its own copy of the bomb against its own (replicated,
so slightly lagged) copies of the hulls, so a bomb that only GRAZES a rival can stop on one peer
and fly on on another. A clean hit stops on all of them. The blast then goes off where each peer's
copy hangs; the launch that matters (the owner's) uses the owner's copy.

**Tap or hold is timed on each peer** (2026-12-30), from its own receipt of the press to its own receipt of the
release, as the charged cannon timed its hold. A pull let go within the network's jitter of the 0.2 s tap time can
be a plant on one peer and a throw on another; an autopilot sends both in one frame, a tap everywhere. The clean
pop's powder is worked on every peer from its own copies of the hull and the bomb, because each peer keeps its own
copy of the pool and sizes the next bomb from it. Not checked on two machines.

## AI

`GrizzlyTriggerBombExecutor`'s **autopilot drive**, on the simulating machine: while the stick is
straight (inside `aiFireStickBand` 0.35) and the pool can buy a full bomb, **tap** a trigger, which plants a full
bomb 6 u ahead; **fly over it** and pop it once it is behind and the throw is aimed (next paragraph), or after
1.5 s — so the AI is thrown forward, away from its bomb, and never leaves one hanging. Its pops are usually clean
ones, so it gets the powder back as a pilot does. Triggers alternate at most every
0.6 s; every step goes through the replicated press/release, so every peer runs the same bomb. With planting off
(`plantTapSeconds` 0) the same tap throws the bomb and the drive freezes it 4.6 u ahead (`aiFreezeDistance`) and
blows it behind, as it did before 2026-12-30.
Gated on the PILOT, so the menu's lava-lamp Grizzly and released companions bomb-jump too.
`aiFireStickBand = 0` turns it off.

**The launch is aimed (2026-12-15, Garrett: "it is far behind in the regatta").** The launch is a straight
throw away from the bomb that the hull cannot steer, and the drive used to blow every bomb once it was behind,
wherever the nose pointed: alone on the Regatta judge's calibration course it took 250 s (Squirrel 60 s), its
nose 30-60 degrees off the next ring most of the time. Now it blows a frozen bomb once the line from the bomb
through the hull points within **25 degrees** of the next ring (`aiLaunchAimDegrees`, against
`AIPilot.ObjectivePosition`; at least `aiLaunchMinSeparation` 6 u from the bomb), or as the hull is about to leave
the blast; and it fires no bomb while that ring is closer than **100 u** (`aiLaunchMinRange`). Judge, 4 fresh
seeds alone: **250 -> 180 s**. Grizzly Time (2 seeds, Legendary): I1 80 -> 72, I2 68 -> 65, I3 95 -> 85, I4 74 -> 86 s.
`aiLaunchAimDegrees = 180` restores the old drive (pop once the bomb is `aiDetonateBehindDistance` 14 u behind).
These times are from before plant and pop: the autopilot now spends two presses on a jump, not four, and gets
powder back, so it will bomb more often. Not measured again.

**Longer launches were measured and are slower** (same judge, 3 seeds each): a 600 u/s ceiling (twice the
distance) took 308-392 s unaimed and did not finish in 400 s aimed; 2 s launches did not finish; 1.5 s took
279 s and 400-450 u/s 182-203 s, against 168 s at today's 300 u/s x 1 s. The rings are about 250 u apart, so a
throw that goes further carries the hull past the ring and it must turn back at its 60 u/s cruise. A further
launch only pays in a race if it can be steered, which Garrett declined on 2026-11-25 (see the top).

## Files

| File | Role |
|---|---|
| `Data Containers/GrizzlyBombActionSO.cs` | Trigger action (side only); press → `OnPress`, release → `OnRelease` |
| `Data Containers/GrizzlyTriggerBombConfigSO.cs` | All tuning + the pure pressure → size / ammo / scale maps and `BombColor` |
| `Executors/GrizzlyTriggerBombExecutor.cs` | Per-trigger state machines, pressure tracking, fire / freeze / detonate, `LaunchSelf`, autopilot |
| `Controller/Projectiles/GrizzlyBombVisual.cs` | The bomb's look: spike crown (+ its generated mesh), pulse, casing shell, braided comet (`Utility/Effects/FacetedWake.cs`), armed beat, danger shade, lit wake |
| `Controller/Projectiles/Projectile.cs` | `Cruises` — constant velocity, no lifetime; `VesselStruck` — every hull the flight touches; `Freeze` latches so a mid-sweep freeze stops at the contact |
| `Controller/ImpactEffects/Impactors/ProjectileImpactor.cs` | Raises `VesselStruck` for every hull, before the domain rule (that rule is the effects', not the listener's) |
| `Data/Enums/VesselVelocityModifier.cs`, `Controller/Vessel/VesselTransformer.cs` | `ShipVelocityModifier.ceiling` + the `ModifyVelocity(…, ceiling)` overload |
| `_Prefabs/Projectile/GrizzlyBomb.prefab` | The bomb (generated) |
| `_SO_Assets/Effects/Effect Containers/Projectile Containers/GrizzlyBombProjectileImpactContainer.asset` | The bomb's impact container — all four lists empty (generated) |
| `_SO_Assets/VesselActions/Grizzly/GrizzlyBomb{Left,Right}Action.asset`, `GrizzlyTriggerBombConfig.asset` | Assets |
| `_Prefabs/Spacevessels/Grizzly.prefab` | Bindings, executor, the bombs' pool / factory / `Gun`, **Ammo** resource, **AmmoBar** HUD |
| `UI/View/GrizzlyHUDView.cs`, `UI/Controller/GrizzlyHUDController.cs` | `ammoFill` / `SetAmmo`, bound to the resource named `Ammo` |
| `Tests/Editor/GrizzlyTriggerBombTests.cs` | Size / ammo / affordability / small-vs-big / launch 3× / danger shades / autopilot; `GrizzlyBombSpikeMeshTests` — the crown is seated (bases inside, radial normals, even spread) |
| `Tools/Build/author_grizzly_bomb_assets.py` | Authors `GrizzlyBomb.prefab` and its container from `GrizzlyShell.prefab` and wires the bombs' pool onto the Grizzly (`--check`) |

## Tuning knobs

`GrizzlyTriggerBombConfig.asset`:

| Field | Shipped | Effect |
|---|---|---|
| `pressureForMinBomb` / `pressureForMaxBomb` / `pressureExponent` | 0.1 / 0.95 / 1 | Pressure window → size 0..1 |
| `ammoIndex` / `minAmmoCost` / `maxAmmoCost` | 1 / 0.08 / 0.35 | Ammo per tap / full squeeze |
| `projectileSpeed` | 180 | Muzzle speed over the hull's; the bomb then cruises at that velocity, unlimited range |
| `minProjectileScale` / `maxProjectileScale` | 2 / 4 | Bomb diameter — small on purpose |
| `sideYawDegrees` | 3 | LT left / RT right |
| `plantTapSeconds` / `plantAheadDistance` / `plantSizeFloor` | 0.2 / 6 / 1 | A tap plants: how short a tap, how far ahead, the least size (2026-12-30) |
| `cleanPopRadius` / `cleanPopRefund` / `cleanPopMinForward` | 15 / 0.2 / 0.5 | The clean pop: how close, the powder back for a full bomb, how squarely forward |
| `widePopRadius` | 25 | Space level 5, Wide Pop: the clean pop's radius while the upgrade is live |
| `rushLaunchesForward` / `rushLaunchGraceSeconds` | on / 0.15 | A blast taken mid-Rush throws along the nose |
| `minBlastScale` / `maxBlastScale` | 20 / 80 (since 2026-11-20; were 50 / 200) | Blast diameter → reach (½: 10 to 40 u) and launch strength |
| `selfLaunchMultiplier` / `selfLaunchCeiling` / `selfLaunchSeconds` / `selfLaunchEdgeStrength` | 11.25 / 300 / 1 / 0.5 | The launch away from the bomb |
| `fallbackDangerColor` / `sideHueShift` | (1, 0.072, 0.105) / 0.045 | Danger shade per trigger |
| `aiFireStickBand` / `aiFreezeDistance` / `aiDetonateBehindDistance` / `aiFireIntervalSeconds` | 0.35 / 4.6 / 14 / 0.6 | Autopilot |
| `aiLaunchAimDegrees` / `aiLaunchMinSeparation` / `aiLaunchMinRange` | 25 / 6 / 100 | Autopilot: aimed launch (180 = unaimed) |
| `fireEvent` / `detonateEvent` | empty | FMOD — ship silent until audio authors them (LOCKED convention) |

`GrizzlyBomb.prefab` → `GrizzlyBombVisual` (authored by the generator — edit there, re-run):

| Group | Fields (shipped) |
|---|---|
| Comet | `wakeWidthFactor` 1.4, `wakeBraidSpread` 0.7, `wakeSeconds` 0.4, `wakeStrandShare` 0.3, `wakeBraidPitch` 6, `wakeSpacing` 0.5 |
| Pulse | `pulseHz` 4 |
| Spikes | `spikesFlightScale` 0.8, `spikesArmedScale` 1.05, `spikesDeploySeconds` 0.22, `spinDegreesPerSecond` 240, `armedSpinDegreesPerSecond` 45; geometry `SpikeBaseRadius` 0.42 / `SpikeTipRadius` 1 / `SpikeBaseHalfWidth` 0.13 (code constants) |
| Shell | from `look_kit/specs/grizzly_bomb_shell.json`: `shellPingHz` 1.6, `shellBornRadius` 1.8, `shellPingRadius` 5.5, `shellInShare` 0.15, `armedShellHz` 3.5, `armedShellFromRadius` 4.5, `armedShellToRadius` 2.3, `armedInShare` 0.2, `armedOutFrom` 0.85, `shellFaceIntensity` 1.5 (bomb radii) |
| Armed | `armedPulseHz` 14, `armFlash` 0.8 |
| Colour | `rimIntensityPeak` / `Trough` 6 / 1.5, `sparkColor`, `sparkMix` 0.45, `coreDarkness` 0.12 |
| LIT | `litRadiusFactor` 1.5, `litWakeSeconds` 0.3 | Ammo regen is `resourceGainRate` on the
Ammo entry of `Grizzly.prefab` (0.15).

The launch more than doubled the Grizzly's top speed (150 → 350 u/s), so **Grizzly Time's circuit
was re-cut** against it — see `Controller/Arcade/GRIZZLYTIME.md` §4.

## In-editor verification

Not run in the editor — no Unity in the authoring sessions. Steps:

1. **The bomb.** Fly a Grizzly (Menu freestyle via the Vessel Changer). Squeeze RT: a **small spiked
   mine** in **red-orange** leaves slightly right of the nose, faster than you, **tumbling**, a ring
   **pinging** out from it, a braided **plasma comet** behind it. Squeeze LT: a **crimson-magenta**
   one leaves left. Both clearly danger-red; clearly different. Ammo bar (orange) drops ~⅓ each.
2. **No friction, no range.** Leave a bomb alone: it holds its speed — it does **not** slow, does
   not stop, does not go off. 10 s later it is still flying (~2 km out) and still yours.
3. **No contact with mass.** Fire a bomb into a wall of prisms: it **passes through** at full speed,
   and the prisms it passes through **light up** in your domain colour as it goes, then fade behind
   it. Nothing breaks, nothing explodes.
4. **Freeze.** Pull RT on a flying bomb, however far out: it stops dead, the comet ends, the
   **spikes snap out** with a little overshoot, the glow **flashes, then flares wide and strobes**,
   the tumble slows, and the ring **collapses inward** onto it, over and over.
5. **Stops on a vessel.** Fire a bomb at an AI or a second player's hull: it **stops on contact**
   (where it touched, not past it), in the same armed look — and does **not** go off. Pull and
   release RT: it detonates there. Your own hull never stops it (fire it from a standstill, then
   fly through it).
6. **Launch away, 3×.** Fly past a frozen bomb and release when it is just behind you: a **huge**
   blast, and **you are thrown forward, hard** — ~7× cruise for a second, ~300 u. Beside you —
   thrown sideways; ahead of you — thrown back.
7. **Other shoves unchanged.** Get knocked back by an enemy blast, or Rush: no harder than before.
8. **Your trail survives** your own blast; an enemy trail inside it breaks; an enemy pilot inside
   it is knocked away.
9. **Pressure.** Hold LT lightly for a moment, then let go: a tiny bomb is thrown, small dip, a 10 u blast. Hold a
   full squeeze, then let go: a 40 u blast.
9a. **Plant and pop (2026-12-30).** Tap RT: a bomb appears just ahead of the nose, already armed (spikes out, ring
   collapsing), and the powder bar drops by about a third. Fly over it and tap RT again: it blows on the PULL and
   you are thrown forward. Tap twice at once, before you reach it: you are thrown back.
9b. **Clean pop.** Pop the bomb just after you pass it: the powder bar jumps back up (about 0.2) and RT's pip
   jumps. Pop it late (well behind you): thrown forward, no powder back.
9b2. **Wide Pop (Space level 5).** Raise Space to 5 (the Trigger Bombs card shows its upgraded icon). Pop a planted
   bomb when it is about 20 u behind you: powder comes back and the pip jumps. Drop Space below 4: the same late pop
   gives nothing back.
9c. **Rush launch.** Plant a bomb, turn so it sits beside you, press Rush (B / T) and pop it: you are thrown
   along your nose, not sideways. Without Rush: sideways.
9d. **The pips.** Two small dots sit at the ends of the powder bar, LT left and RT right, in each bomb's own
   colour: dim with no bomb, half lit while the trigger is held, lit while a bomb flies, lit and beating while
   one waits (planted or frozen). The Space card flashes on every blast.
10. **Turn end** with a bomb cruising or frozen: it disappears with no blast.
11. **X does nothing** in any mode (2026-10-16).
11b. **Claw:** LB to PLASMA CLAW. Feather LT: a short, narrow claw from the left front; squeeze: the full
    55 u claw of four red talons. RT the same on the right; the two splay apart. Enemy prisms the fingers touch burn; nothing between or beyond them does. Hold
    one: its whips dim and it cuts out after ~2-3 s; let go and it refills in ~2 s.
11c. **Sniper:** LB to SNIPER. Hold LT: the scope PiP opens. RT: a round; the PiP rides it
    while LT is held; let go and the PiP closes. RT again within 3 s does nothing.
11d. **Bombs off:** fire a bomb, switch to the claw: the bomb vanishes without a blast; the
    triggers spray, they do not bomb.
12. **AI** — an AI Grizzly plants a bomb at its nose, flies over it and pops it behind, lunging forward each
    time, and leaves none hanging.
13. **MPPM two clients** — each peer sees the other's bombs in their two shades, cruise, freeze
    (on the trigger and on a hull) and blow in the same places.
14. **Console clean** — no `[GrizzlyTriggerBomb]` errors; no missing-script warnings on
    `Grizzly.prefab` or `GrizzlyBomb.prefab`; no pink (missing-shader) comet or ring.

## Follow-ups

- **A bomb nobody freezes flies forever.** That is the ask (no distance limit), and it is retired on
  turn end — but in an endless freestyle session a forgotten bomb keeps flying (one per trigger, a
  few hundred metres a second) until the pilot pulls that trigger again, so float precision far
  from the origin is the only thing it will eventually meet. If that ever shows, a soft cap (retire
  silently past N km) is one line in the executor's `Update`.
- **The core's `_Spread` inflation** (see "Note on size") makes the visible bomb 2 units wider than
  its authored scale. Zeroing `_Spread` in the core's property block would make the table's sizes
  true, at the cost of shrinking every bomb — a look decision, not made here.

- **Two elements scale the trigger bombs (2026-12-11, canon findings empty-scalings and tempo-leaks).**
  **Space** (this card) is the throw's reach: `throwReach` multiplies `projectileSpeed`, x1 at rest
  (180 u/s) to x1.35 at Space 10 (243 u/s, under the 250 the design owner called too fast on
  2026-10-16); it moved here from the retired charged cannon's explosion size. **Charge** (the Dig In
  card) is the bombardment: `dugInBlast` widens the blast of a bomb fired while dug in, x1 to x1.5.
  Both read the owner's level (`EvaluateAsOwner`) so every peer flies and sizes the same bomb. Blast
  width stays Charge's (the fleet's reading, `Docs/Canon/grammar.yaml`), not Space's.
- **Space 5 is Wide Pop since 2026-12-30** (Yash's choice; queued for Garrett): a clean pop counts from 25 u instead
  of 15 u. Until then the map said "Safe Detonation" (friendly fire off), which was gated only on the retired cannon
  (`GrizzlyChargedShotActionExecutor.SpaceUpgradeActive`) and granted nothing on the bombs, because they spare the
  pilot's own domain at every level (`AffectSelfOverride = false`). The cannon's old gate is still in its code and
  cannot be reached by a player (nothing fires the cannon). The card's upgraded icon was
  redrawn on 2026-12-31 (`Grizzly_WidePop.png`, the old file renamed with its guid kept; `icon_kit/specs/grizzly.py`):
  the bomb's blast low and behind, two fronts widening out of it, the hull beyond them. Not yet seen in Unity.
  An older idea for this slot, Cluster Bomb, is still listed as proposed in `Docs/LoopAtlas/model/fleet/Grizzly.yaml`.
- **Per-trigger HUD pips (2026-12-30).** `GrizzlyHUDController` binds `OnBombStateChanged`,
  `OnBombDetonated` and `OnCleanPop` to two pips on `Grizzly.prefab` (`BombPipLeft`, `BombPipRight`, at the ends of
  the powder bar), tinted with each bomb's own colour. Written into the prefab by hand; not seen in the editor.
- **The Shift keys.** The bombs sit on the two Shift keys on a keyboard, and plant and pop is a tapping gesture:
  five quick taps of one Shift key open Windows Sticky Keys. Not tested in the game. The mouse buttons are the
  other binding.
- **The cannon still launches along the nose, under the shared 100 u/s cap.** If it should push
  away from its blast too, or throw harder, that is one branch in
  `VesselImpulseByExplosionEffectSO` (its self path) — a design call, not made here.
