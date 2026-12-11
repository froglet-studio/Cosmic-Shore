# Thresher — the wrecking ball

**Status: PROTOTYPE, flyable from Toy Box > Vessel Changer, not yet opened in Unity by anyone.**
`VesselClassType.Thresher = 14` (named for the thresher shark, which stuns prey with a whip of its
tail; a thresher is also what a flail is). A small, nimble two-stick ship towing a heavy wrecking
ball on a chain. Turn hard and the ball whips round; wind the chain out and let it reel in, and the
ball cracks red-hot through everything. The **chain slices**, the **ball is always destructive**,
and prisms are **binary** — there is no partial damage anywhere. The chain's kills **charge** the
ball's next explosion; the hull **spawns in Mass Mode**, where the ball builds instead of breaking,
and **A** toggles it off to break and back on to build;
an **omni crystal** windmills the ball round the ship (§2a–2c, added 2026-10-13). Since the
own-vessel pass (2026-10-13, `cece/dazzling-hypatia-nmdhle`) it flies its **own hull** — a faceted
thresher shark whose long scythe of a tail hangs along the chain like its last links and cracks like a whip — tows a faceted
**morning-star** ball, and wears finished icons (§5b). Its race is **Thresher Time**
(`Controller/Arcade/THRESHERTIME.md`). **The ball threads race rings as the hull does** (Garrett,
2026-10-19: "the thresher should activate rings like in its racing game with either the vessel or the
ball"): every gate race (Thresher Time included), Skim Race's rings and the arcade previews' rings count a
crossing of the mouth by either (`IRingThreadProbe`, which `ThresherExecutor` implements; §5b).

The mechanic was prototyped in a 2D browser sandbox (cruise 380 u/s). Every chain dial is authored
in the sandbox's units and scaled to this game by one factor (§4), so the two read side by side.

## 1. Controls (two-thumb flyer)

**Since 2026-10-13 both triggers are ANALOG** (`dials.analogTriggers` on in `ThresherConfig.asset`, graduated
from the Thresher Plant Lab round 2, `Docs/Studios/THRESHER_PLANT_LAB.md`; physics in §4a):

| Input | What it does (analog, shipped) |
|---|---|
| **LT depth** (Plant) | A **brake**. A partial pull slows the ball and swings the ship round it like a sliding anchor (the deeper, the more of the chain's pull the ship feels). Only a **full pull** (`fullPull` 0.97) stops the ball, along an S-curve of whatever speed is left, and the ship hooks onto the orbit round it from that moment. |
| **LT eased below `letGoBelow`** (0.9) | Let go: fly off along the tangent, or (launch view up) arm the aimed launch — exactly the old LT-up. A ball let go while still stopping keeps its own speed. |
| **RT depth** (Winch) | The chain's **rigidity**, flipped from the old winch: **released = slack** (a soft bungee the turns and the spin carry the ball, or a planted ship, out on), **pulled = rigid**. Tightening reels the ball in and spins it up by angular momentum — the old crack — at most `rigiditySlew` 2/s of the trigger's travel per second. There is no READY cue: when a tightening will crack past smash speed is left to feel (Garrett, 2026-10-20). |
| **Both at a full pull, planted** | The camera switches to the launch view (§5a) — only then. Easing RT below `letGoBelow` for `spectateDropSeconds` 0.25 hands it back (a shorter sag is ridden out). |
| **Both pulled FAST** (the snap, 2026-10-30) | LT from rest to both triggers full inside `snapAimSeconds` 0.25 s: the crosshair keeps the line you were **flying before the pull**, and the camera goes straight into the launch view along it instead of riding the hook and spin (§5a "Snap aim"). Every depth on the way still brakes, anchors and stiffens exactly as above. |

A device with no analog trigger channel (touch, the one-thumb mouse) and every remote replica read a
press as a FULL pull and a release as none (`ThresherExecutor.PollTriggers`). On a phone, both thumbs off a
planted spin read as both triggers full (§1 "On a phone", 2026-10-21). With `analogTriggers` off the
digital table below is the behaviour (the class defaults, which `ThresherChainSolverTests` pins).

The digital controls (until 2026-10-13; `analogTriggers` off):

| Input | Gamepad event | Touch event | What it does |
|---|---|---|---|
| Sticks | — | — | Normal flight, exactly a Squirrel's (vector flight model, 120°/s pitch/yaw). Turn one way and snap back to whip; pitch and yaw snaps both work. |
| **RT hold** (Winch) | `RightStickAction` (1) | `OnlyRightStickAction` (11) | Let chain out (`payOut`) up to `maxLen` × `chainReachScale` (Space, since 2026-12-11): longer reach, slower whip. |
| **RT release** | | | Chain reels in fast (`reelIn`) conserving spin — **the crack**. No cue says when a release will reach smash speed: players learn it by feel (the lime READY chain was removed 2026-10-20). |
| **LT hold** (Plant) | `LeftStickAction` (2) | `OnlyLeftStickAction` (12) | The ball skids to a stop (`skidSeconds`, still destructive) and becomes a pivot; the ship swings round it, faster every lap. RT up winds you in and spins you faster; RT held lets you out. The sticks keep a **low-sensitivity** say: they steer your path round the ball at `pivotSteer` 45 °/s (under half of free flight's 120), never the spin. |
| **LT release** | | | Fly off along the orbit's tangent — or, while the camera spectates the spin, along the **aim** the sticks have set (§5a): the ship keeps circling and leaves from the launch point whose tangent is the aim (at most a lap later), always at the **launch boost** (`launchBoost` ×4.8 the orbit's speed, whatever the timing); the ball is yanked after you (`yank`). |
| **A press** (Mass Mode) | `Button1Action` (6), shared map | `Button1Action` (on-screen button) | **Toggle** Mass Mode (§2b). The release is ignored (rule 37). |

The trigger bindings use the Squirrel's InputEvents slots, so no input plumbing changed. Keyboard:
Left/Right Shift; one-thumb mouse: LMB/RMB. Digital: the triggers are read as press/release EDGES only.
Analog: the depths come from `InputStatus.LeftTriggerAnalog` / `RightTriggerAnalog` (the gamepad's real
trigger; the keyboard and mouse strategies write 0 or 1), falling back to the edges.
Mass Mode is `Button1Action`, which the gamepad strategy fires from `buttonSouth` (A on an Xbox
pad; the enum's own comment says "X" and is stale) and the keyboard from Space; it lives in the
SHARED map (`_inputEventShipActions`), so every device resolves it the same way.

### On a phone (2026-10-21)

Garrett, 2026-10-21: "the thresher's aimed launch should be both thumbs off and aimed with gyro". A phone's
triggers are thumb LIFTS (`TouchControlProfile` ThumbLifts, `Resources/TouchControlProfiles.asset`), read as a
full pull or none, and a phone can never hold both: lifting the second thumb lets go of the first. So the pad's
"both triggers full during a spin" was unreachable, and with it the launch view and the aimed launch. Now:

| Thumbs | Event | What it does |
|---|---|---|
| Both down | the sticks | Two-thumb flight. |
| **Lift the RIGHT thumb** | `OnlyLeftStickAction` (12) → Plant | LT at a full pull: the ball stops and you swing round it. RT is released, so the chain is slack and the launch view never comes up on a plant alone. |
| **Lift the LEFT thumb** | `OnlyRightStickAction` (11) → Winch | RT at a full pull: the chain rigid. |
| **Both off while planted** | `IdleAction` (4) press → `ThresherTouchLaunchAction` | Read as **both triggers full**: the plant holds, the chain pulls rigid at its slew (~0.5 s, reeling the ship in and spinning it up), and once the spin qualifies the **launch view** comes up exactly as on a pad (§5a). **Tilt the phone to aim the crosshair**: turning it like a wheel swings the launch point round the circle, tipping it pitches the aim and the orbit with it. Tilt neutral is how you held the phone when the last thumb lifted. |
| **A thumb back on the glass** | `IdleAction` release | The pad's LT let-go: in the launch view it **arms the aimed launch** (it leaves from the crosshair's point at `launchBoost` ×4.8 and flies the launch line, §5a); with no launch view up it lets go on the orbit's tangent at once. |
| Both off while towing, or after the Winch lift alone | `IdleAction` press | Tilt flight only; nothing is planted. |
| **Mass Mode** | its card | Toggle (§2b). Because the card is a button, a lift waits `liftDeferSeconds` 0.12 s and is dropped if the finger lands on the card. |

- **How the tilt aims.** The profile's `tiltSteersWhileIdle` makes the tilt a virtual thumb with no thumb on the
  glass, written into the inputs exactly as one mirrored thumb (`XSum` = yaw from the wheel-turn, `YSum` = pitch
  from the tip). The launch view's aim reads those same `XSum` / `YSum` (`ThresherCameraFraming.TurnAim`), so the
  tilt reaches the crosshair with no code of its own; tilting before the view is up leans the orbit at
  `pivotSteer` as a stick would.
- **The ordering, and why the spin survives it.** When the last thumb leaves the glass, `TouchInputStrategy`
  raises, on one frame and in this order, the RELEASE of the lift's event (Plant → `ThresherExecutor.EndPlant`:
  1 → 0 lets go of everything) and then the PRESS of `IdleAction`. Both go through the one ordered press/release
  path (`R_VesselActionHandler`: owner → server → every peer, the owner's own copy included), so every peer runs
  them back to back. With analog triggers `EndPlant` only lowers the held flag and the let-go waits for the next
  trigger poll, so when the idle press runs the ball is still planted: `ThresherTouchLaunch` holds, and that poll
  reads LT and RT at a full pull instead of letting go. The spin, the chain and the ball never see the release.
  A phone's Plant release also starts a **one-poll grace** (a planted ball's LT reads full for one more poll) in
  case the two events ever land a frame apart; it costs a phone's plain release (a thumb landing back) one frame.
- **Every peer decides it the same way** (vessel rule 48): from the replayed press and release events, the
  replicated input device (`InputStatus.ActiveInputDevice`, read for the grace) and the chain's own mode - never
  from the local touch count or the camera. `IdleAction` is bound in the prefab's TOUCH override map only, so a
  pad, keyboard or mouse never reaches the hold: their path is unchanged.
- **Analog triggers only.** With `analogTriggers` off, `EndPlant` lets go at once, so the idle press finds the ball
  free and nothing is held (the digital Thresher keeps its old phone controls).
- **Code**: `Controller/Vessel/ThresherTouchLaunch.cs` (pure: the hold, the grace, the ordering argument),
  `ThresherExecutor.BeginTouchLaunchHold` / `EndTouchLaunchHold` / `PollTriggers`, `ThresherActionSO`
  `TouchLaunch` (3), `_SO_Assets/VesselActions/Thresher/ThresherTouchLaunchAction.asset` bound to `IdleAction` in
  `Thresher.prefab`'s `_touchActionOverrides`. The launch view's grip is one predicate,
  `ThresherCameraFraming.LaunchViewGrip`. Six tests in `ThresherAnalogTriggerTests` (`Touch_*`) fly it with the real
  solver; four mutations of the hold (no RT, no grace, a grace that stops a free ball, an armed launch re-held)
  each fail one.
- **Not yet flown on a phone** (In-editor verification P1).

## 2. What the ball and the chain do to prisms

| Ball state | Colour | Rival prism | Own-domain prism | Explosion |
|---|---|---|---|---|
| Below smash speed | your **domain** colour, brightening toward smash | **destroyed** (`Prism.Damage`); the ball keeps `crushKeep` of its speed | **bounces** off (restitution `bounce`) | none |
| At / above smash speed | **red** (palette danger) | destroyed; the ball keeps `plough` → `ploughHot` | **destroyed** | **yes, destroys every domain** |
| …with Space L5 **Breaker** | red | destroyed — **super-shielded included** (direct hits) | destroyed (super-shielded too) | yes |

(Charge L5 "Lit", which spared your own domain, was retired 2026-10-13 round 3 — rule 26; the hot
ball is always red now.)

- **Every kill goes through `Prism.Damage`** with the ball's own velocity as the impact vector (the
  Rhino sword's contact-velocity idea at its core: a point mass's contact velocity IS its velocity),
  so debris flies along the ball's path and shields behave exactly as for every other hull — a
  shielded prism pops on the first hit and dies on the next contact; a super-shield holds.
- **The explosion** is the Grizzly's blast (`AOEGrizzlyExplosion.prefab`) spawned at the contact
  through `ExplosionHelper`, **45 u** diameter × the chain's energy multiplier (§2a), `AffectSelfOverride`
  **on** (all domains). At most one per `explosionMinInterval` (0.08 s), so a hot ball
  through a row makes a string of blasts rather than one per prism. Its container is knock-back only
  (no scoring); an unlit blast near your own hull can knock you too.
- **Sweep, not colliders**: the ball's path each frame is swept as a sphere through
  `PrismSpatialIndex.QuerySegment`, nearest-first, so a fast ball never tunnels. Each prism is hit
  once per contact; a bounce ends that frame's path.
- **The chain slices rivals and shields its own — taut or slack** (2026-10-13; it used to cut only
  while taut): the 24 verlet links are GAMEPLAY (`ThresherChainLinks`, stepped in the chain step on
  every peer). Every **rival** prism a link touches is `Prism.Slice`d along the plane the chain is
  sweeping, debris at that link's own velocity, and each kill banks energy (§2a); every
  **own-domain** prism it touches is **shielded** (`ActivateShield`, untimed). Already-armoured own
  mass is **LIT** instead (2026-10-20, `Docs/LIT.md`: the cord used to pass through it with no
  response, which read as a clip). A shielded rival loses its shield to the first cut and dies to
  the next; a super-shielded one refuses with its deflection jiggle. (Space L5 Reaper Chain, which used to gate slack and shielded cuts,
  was retired 2026-10-13 — both are the base now; rule 26.)
- **Enemy vessels — petals only** (the LOCKED PvP rule, `Docs/claude/IMPACT_EFFECTS_AND_AUDIO.md`).
  The ball's swept path and every chain link reach an enemy hull within `vesselHitRadius` 4 u (plus
  the ball's radius / the chain's cut width). A contact is a scored **Strike** that **steals**
  `vesselHitPetals` petals per element (**Charge**: 1 at rest → 3 at full) through
  `CombatHitDrain.TryAdmit` (a warded pilot is neither scored on nor robbed; `vesselHitCooldownSeconds`
  1 s per victim) and `ElementalTransfer.ApplyAllAuthoritative`, then raises `Event_CombatHitStats`.
  It is decided only on the machine that owns this hull (`IsDecidedHere` + `IsNetworkOwner`), because
  every peer simulates the ball. Nothing else touches the victim — no knock-back, no prism of theirs.
  **Charge L5 "Magnet"** pulls a free ball toward the nearest enemy hull within `magnetRange` 150 u at
  `magnetAcceleration` 220 u/s² (it moves only your ball).
- **Own fresh trail**: the fleet's one rule (`SelfTrailContactConfigSO.SuppressesSkimContact`) — the
  ball and chain ignore prisms this pilot laid within the grace window (Mass Mode's ball trail
  included — it is stamped with the pilot's `ownerID`).

## 2a. Chain energy — the chain's kills charge the ball

Every prism the chain **destroys** (a cut that only pops a shield banks nothing) banks
`energyPerSlice` 1 in the ball, up to `energyMax` 70. The ball's next hit on a **rival** prism
releases the whole bank as an explosion **even below smash speed** — the same Grizzly blast as a
smash — and a smash's own explosion spends it too. The bank multiplies the diameter:
`× min(energyMaxDiameterScale, 1 + energyDiameterPerUnit 0.1 × energy)`, where the cap is **Charge** (Space until
2026-12-11): ×4 at rest → ×8 at Charge 10 (floor ×2). So 10 slices = ×2 (90 u); 30 = ×4 (180 u, the rest
cap); 70 = ×8 (360 u) only at Charge 10. The **Space card** shows the bank as a fraction of that cap. A hit that
lands inside `explosionMinInterval` keeps the bank for the next one. The ball's rim burns toward
white with the bank (`energyRimTint` 0.6 at full), so a charged ball reads as explosive before it hits. It was
lime (the CTA colour) until 2026-10-20; Garrett: the exact amount is on the Space icon, so the ball keeps its own
hue and only shows that it is charged.
Own-domain bounces never spend it.

## 2b. Mass Mode (A, toggle) — the ball builds instead of breaking

**The default** (Garrett, 2026-10-21): every Thresher spawns in Mass Mode (`ThresherExecutor.Initialize`,
which also runs on a vessel swap), so a fresh hull builds until its pilot presses A. The AI pilots never
press A, so an autopiloted Thresher stays in Mass Mode.

| Ball touches… | Mass Mode does | Speed cost |
|---|---|---|
| a **rival** prism | **steals** it (`Prism.Steal` — a shielded rival sheds its shield first and changes hands on the next touch; super-shielded refuses), banking `energyPerSteal` 0.5 | none |
| an **own-domain** prism | **shields** it (`ActivateShield`, untimed; an already-armoured prism is LIT, `Docs/LIT.md`) | none |
| anything, at any speed | **never explodes** and never destroys — the bank is held, not spent | — |

- **The ball lays a trail**: one prism of the pilot's domain per `massTrailSpacing` 6 u of the
  ball's own travel, `massTrailPrismScale` (8, 0.75, 5.5) × **Mass** (`massTrailScale` ×1 → ×2 on
  every axis, admitted past the pool's scale window), oriented along its path; **Mass L5 "Armoured
  Trail"** lays them **shielded**. Laid through the
  hull's OWN spawn channel and prism type (`VesselPrismController.PrismSpawnChannel` /
  `SpawnPrismType`), so it is ordinary conserved trail mass. Owed in distance, paid in whole
  prisms, at most `massTrailMaxPerFrame` 3 per frame with the excess dropped (rule 17). The prisms
  go into a `Trail` the executor owns (never the hull's wake), so they are a ribbon and
  identity-testable. A planted ball does not move and lays nothing.
- The chain still slices in Mass Mode, and its kills still bank.
- The ball wears its domain's **lit** colour in Mass Mode (it never shows red: it does not smash).
- Leave Mass Mode (A) and the next rival hit spends everything banked.

## 2c. Windmill — an omni crystal

`ThresherWindmillByCrystalEffectSO`, the one entry added to `ThresherImpactorDataContainer.
vesselCrystalEffects` (the OMNI list — elemental crystals dispatch elsewhere and still only level
an element). For `windmillSeconds` **12** (doubled 2026-10-13) the ball circles the **ship** at `windmillSpeed` 1000 sandbox
(184 u/s — between smash 129 and white-hot 240, so it is red-hot all the way round) in the plane
ACROSS the ship's flight, like a windmill's sails, at the chain's length — the winch still works,
so RT sizes the windmill. The ship flies on untouched; the ball eases onto the circle at the reel
rate rather than teleporting. A planted pivot is abandoned; an LT release mid-windmill does not cut
it short; a second crystal tops the clock back up, never stacks it. When it runs out the ball is let
go at the speed it has and the rope takes over. It sweeps and explodes exactly as any hot ball (or
steals/shields in Mass Mode). Runs on every peer: `VesselImpactor.ExecuteOmniCrystalImpact` is
routed to all of them.

## 3. Elements (re-cut 2026-10-13, round 3, from Garrett's spec) — one parameter per element

| Element | Ability | Scales (`ThresherConfigSO`, `EvaluateReplicated`) | Level 5 |
|---|---|---|---|
| Charge | **Wrecking Ball** (passive) | `vesselHitPetals` 1 → 3 petals per element the ball or chain steals per enemy-vessel hit (floor 0.5) | **Magnet** — the free ball is drawn to enemy vessels |
| Mass | **Mass Mode** (A, toggle) | `massTrailScale` ×1 → ×2 on the size of the ball's Mass Mode trail prisms (floor ×0.5) | **Armoured Trail** — those prisms are laid shielded |
| Space | **Winch** (RT) | `chainReachScale` ×1 → ×1.4 on `maxLen`, how far the slack chain lets the ball out (never under ×1; since 2026-12-11) | **Breaker** — a red ball's direct hit destroys super-shielded prisms |
| Time | **Plant** (LT) | `spinMultiplier` ×1 → ×1.75 on spin-up rate and cap — how fast the spin winds up to launch speed | **open (design needed)** — "Perfect Release" (a timed launch ×1.6) retired 2026-10-13 when every aimed launch took the boost |

**2026-12-11 (canon `finding:strike-in-space`, Garrett's overnight build):** the Space row read as strike, so
`energyMaxDiameterScale` (×4 → ×8, same numbers) moved to **Charge**, beside `smashSpeedScale` (both are the ball's
harm), and Space took back a reach: `chainReachScale` ×1 → ×1.4 on `maxLen` (the Charge row's petals text above is
older still: petals per hit is fixed at 1 since 2026-11-18 and Charge sets the smash speed). The ×1.4 keeps a full
let-out's camera need (~290 u overhead at rest) inside `cameraMaxDistance` 450 u.

Retired by this re-cut (rule 26 — each old gate is deleted, not left beside the new one): Charge
"Lit", Mass "Wrecker" (and the ball's Mass-scaled weight/radius: the ball is now a fixed size),
Space "Reaper Chain" (and the Space-scaled chain reach: `maxLen` is fixed), Time "Slingshot", and
the Charge-scaled explosion size. Upgrades are read through the replicated unlock bits at the
moment of use (`MagnetActive`, `ArmouredTrailActive`, `BreakerActive`; Time's slot is open, its gate deleted). The scalings use `EvaluateReplicated`, not
`EvaluateLive`: every peer simulates the ball and element levels do not replicate.

**One L5 per element (rule 26).** The hull is a Squirrel clone, and the Squirrel's containers gate
their own upgrades on Charge, Space and Time. The Thresher runs forked containers without them —
`ThresherImpactorDataContainer` (no crystal blast, no lifeform wither), `ThresherSkimmerImpactor
DataContainer` (no steal, no overtake) and `ThresherSkimmerBoostPrismEffect` (skim boost with no
element scaling and no danger-bonus gate) — and its skimmer's Space-scaled size and self-skim are
off. `element_ability_table.py Thresher` reads 4/4 / 4/4 / 4/4 with only the Thresher's own gates.

## 4. Chain physics (`ThresherChainSolver`, pure C#)

- **Ball**: a point mass with drag (`ballDrag`). **Rope**: a position-based max-distance constraint,
  mass-weighted (the ship takes `tug × m/(1+m)` of the overshoot, ship mass 1). A taut chain cancels
  the ball's outward speed and keeps its tangential speed: turning whips the ball round.
- **Floor**: the rope never drags the ship below `minShip ×` its throttle target.
- **Reel in** conserves `v_tangential × r` (capped at `reelSpinCap` per change); **pay out** spends
  spin by `sqrt(oldL/newL)`. **Crack**: a slack chain snapping taut throws `crack` of the cancelled
  radial speed sideways.
- **Lock**: `Plant()` skids the ball (`skid`) for `skidSeconds`, then it is a pivot; the ship orbits
  at `max(|v| × lockKeep, minShip × cruise)` (no stall even planting straight at the ball), spinning
  up by `lockSpin` to `lockMax × cruise`. `Release()` yanks the ball at `yank ×` the ship's velocity.
- **Steering while planted** (`SteerPivot`): the stick, mapped through the hull as the way the nose
  would move, turns the ship's heading about the CHAIN — the only turn a taut chain allows — by at
  most `pivotSteer` (45 °/s) × dt; its in-plane part is ignored. Held, it bends the orbit off its
  plane the way turning bends a path on a globe (the ship steers over the sphere round the ball).
  Speed, radius and spin are untouched, and it is ignored while towing, where the sticks fly the
  hull directly.
- **Bounce** reflects only the inward velocity component and puts the ball at the contact point.

Scale `k = gameCruise / sandboxCruise = 70 / 380 = 0.1842` on every speed and length; rates and
shares are unscaled, so every timing matches the sandbox. `gameCruise` 70 is the prefab's neutral
throttle target (`DefaultMinimumSpeed 15 + 0.5 × DefaultThrottleScaler 110`).

| Dial | Sandbox | Game | Meaning |
|---|---|---|---|
| `restLen` / `maxLen` | 120 / 760 | 22.1 / 140.0 u | chain reeled in / let out (fixed 2026-10-13 to 2026-12-11; Space scales `maxLen` again, ×1 → ×1.4, `chainReachScale`) |
| `payOut` / `reelIn` | 1000 / 1800 /s | 184.2 / 331.6 u/s | winch rates (full let-out 0.64 s, full reel 0.36 s) |
| `reelSpinCap` | 1.6 | 1.6 | spin multiplier cap per change |
| `ballDrag` / `ballMass` / `tug` | 0.35 / 0.4 / 0.2 | same | drag (1/s), mass, ship's share of the yank |
| `minShip` / `crack` | 0.6 / 0.6 | same | tug floor; crack share |
| `smashSpeed` / `whiteHotSpeed` | 700 / 1300 | 128.9 / 239.5 u/s | red-hot threshold; hottest (longest hit-stop, best plough) |
| `plough` / `ploughHot` / `crushKeep` | 0.9 / 0.97 / 0.85 | same | speed kept per kill: hot, white-hot, below smash |
| `bounce` | 0.6 | 0.6 | restitution off own-domain prisms |
| `ballR` / `maxBall` | 17 / 2600 | 3.13 u / 478.9 u/s | swept radius; speed cap |
| `skid` / `skidSeconds` / `lockKeep` | 7 / 0.3 s / 1 | same | plant brake, duration, speed kept |
| `lockSpin` / `lockMax` / `yank` | 220 /s² / 2.2 / 0.5 | 40.5 u/s² / 154 u/s / 0.5 | spin-up (× Time), cap (× Time), unlock yank |
| `pivotSteer` | 45 °/s | 45 °/s | full-stick steering while planted (a rate, unscaled; 0 = sticks ignored) |
| `hookTurnRate` / `hookReturnRate` | 300 °/s / 5 /s | same | hook-on: heading turns onto the orbit at most this fast; the swing-out's stretch is reeled back by a critically damped spring at this rate |
| `windmillSpeed` | 1000 | 184.2 u/s | the omni-crystal windmill's sail speed (§2c) |

Measured feel (`Tools/Build/thresher_chain_harness`, 60 Hz, rest levels; peak ball speed × smash):
steady turns reeled in 15/30/60/90/120 °/s → 0.62/0.74/0.94/1.09/1.21, let out → 0.54/0.52/0.38/0.38/0.38
(the 140 u chain is longer than the turn circle — 70/ω, 67 u at 60 °/s — so a let-out ball falls
slack in a steady turn and only the reel cracks it).
Wind up, turn at 120 °/s for T, snap back 0.1 s, release: T 0.3/0.5/0.8/1.2 s → 0.67/0.94/1.34/1.74.
**The reel is the crack, not the snap** — the snap alone never reached smash in the grid swept.
Orbit from cruise (× cruise, RT up): 1.02 at 0.5 s, 1.31 at 1 s, 1.88 at 2 s, 2.19 at 3 s.

## 4a. Analog triggers (shipped 2026-10-13; `ThresherChainSolver`, `Settings.Analog`)

A line-for-line port of the Thresher Plant Lab's round-2 model. `Tools/Build/thresher_plant_lab/parity.cjs`
holds the lab page's solver to this C# frame by frame on 4 digital and 5 analog scripted flights, and holds
`ThresherConfig.asset`'s 20 analog dials equal to the lab's "Analog triggers" preset.

- **One entry point per frame**, before the hull moves: `ThresherChainSolver.AnalogTriggers(lt, rt, fullPull,
  letGoBelow, ...)` (called from `ThresherVesselTransformer.Update` through `ThresherExecutor.PollTriggers`).
  RT becomes `Rigidity` (slew-limited); LT's depth brakes; a full pull starts the stop
  (`AnalogBeginStop`); below `letGoBelow` while stopped or planted it returns `LetGo`, and the executor
  lets go or arms the aimed launch.
- **Towing**: the chain is a one-sided spring at `restLen` (22 u), natural frequency from `chainSlackRate`
  1.2 rad/s (released) to `chainRigidRate` 30 rad/s (pulled) on a log scale (`rigidityCurve`), damping
  ratio `chainDamping` 0.8, with the chain's full 140 u as a stiff limit. **Sub-stepped** (ω·h ≤ 0.15): a
  30 rad/s spring at 30 fps is otherwise at the edge of stability. The braking ball (`analogBrake` 4/s ×
  depth^`analogBrakeCurve` 1.5) hands the ship `tug share + rest × depth^analogAnchorCurve` (2) of the
  chain's pull — the sliding anchor.
- **The stop**: an S-curve of the ball's speed over `1.5 × speed / stopDecel` (`analogStopDecel` 2443
  sandbox = 450 u/s² peak). The ship's hook starts at the same moment, round the stopping ball: an
  S-curve (`analogHookSeconds` 0.5) plus a CARRIED turn that starts at the ship's own incoming turn rate.
  A plant within 30° of straight away from the ball orbits in the hull's own turning plane, the way the
  ship is already turning, and the orbit's direction never flips once chosen.
- **Planted**: the stretch past rest length is an elastic state springing toward the stretch where the
  orbit's outward pull balances the chain at the current rigidity; spin is conserved (r × v) as it moves.
  Its rate starts at `hookReturnRate` and ramps to the chain's over 0.5 s, from the ship's real stretch,
  with its target eased in, so the handover from the hook has no one-frame snap. Spin-up fades in over
  `spinEase` 0.4 s. `yank` is 0 in the asset: the ball leaves the pivot at rest and the chain draws it up.
- **Measured** (lab scorecard, 60 Hz, 6 seeds × 3 flights; shipped digital → analog): ball stop 24 → 7 u/s
  in one frame; hull jolt at the catch 6 100 → 2 200–3 900 °/s²; on leaving 65 000 → 4 700–5 500; on the
  wind-in 59 000 → 9 300–11 000; camera 14 400 → ~1 500; catch time 0.95 → 0.51–1.59 s (by pilot);
  exit drift 0.5 → 7–9° (the release wind-down's cost; aimed launches no longer wind down since 2026-10-30, §5a).

## 5. Feedback and look

- **Hit-stop**: one per whip (the combo's first smash), 30 → 90 ms by heat, local pilot only. Solo
  sessions drop `Time.timeScale` to 0.05 (AstroLeague's pattern, restoring to constants); multiplayer
  freezes only this hull and ball (`ThresherVesselTransformer.Update` skips the frame).
- **Shake** (`CustomCameraController.Shake`) scaled by heat; a crush shakes lightly. **Haptic**:
  `HapticController.PlaySkim(lerp(0.45, 1, heat))`. **Combo**: one world counter `x2, x3…` per whip.
- **Audio** (all **shipped EMPTY**, LOCKED FMOD convention): `smashEvent`, `crushEvent`,
  `bounceEvent`, `sliceEvent`, `plantEvent`, `yankEvent` on `ThresherExecutor`.
  The abilities' own sounds live on `ThresherAudioController` (root of `Thresher.prefab`, 2026-11-04):
  `morningStarLoop` (passive loop positioned on the ball every frame with its velocity; drives `Ball Speed`
  = `Gauge01` and `Ball Hot` = smash speed), and for each trigger a press event (`leftTriggerEvent` /
  `rightTriggerEvent`, stopped with fade-out on release; drives `Trigger Depth`) plus a release one-shot
  (`leftTriggerReleaseEvent` / `rightTriggerReleaseEvent`). Edges come from the executor's
  `PlantPressed/PlantReleased/WinchPressed/WinchReleased` events; local pilot only by default.
- **Look**: a studded ball that rolls — since 2026-10-13 a faceted **morning star**
  (`ThresherBallForm`: an 80-facet core at the gameplay radius and twelve five-sided spikes on the
  icosahedron's axes, one shared mesh, one renderer; it replaced a runtime sphere and six cube studs) on
  **`ThresherBallMaterial` / `ThresherBallFresnelShader`** — the game's own fresnel convention, a
  dull body under a bright rim, `lerp(_DarkColor, _BrightColor, (1 − N·V)^1.5)`. Power 1.5, not the
  crystals' 4, because the ball is a few units across and often 100+ u away: area-weighted the rim
  is 23% of the disc (a crystal's is 6.7%, a hairline that would be sub-pixel here). The flat studs
  flare edge-on and go dull face-on, which is what makes the roll readable. Colours (`ThresherConfigSO`
  § Ball shading) are the §2 hue normalised by its max channel: a slow ball's body sits under the
  bloom threshold (0.16) and brightens toward 0.4 as it nears smash; a hot ball's body sits ON the
  0.5 bloom clamp (the whole ball blooms) and its rim whitens with heat; nothing exceeds 1.0
  (tonemapping is None, `Docs/PALETTE.md` §2.2). Compiled with DXC (both passes, ± instancing). The
  drawn ball's ROLL is capped at `ballMaxVisualSpin` 540 °/s: a white-hot ball truly rolls ~7000
  °/s, which at 60 fps strobed the studs backwards (wagon-wheel) and read as jitter. **No dial on
  the ball** — the heat gauge lives only on the HUD's Charge card. A skid trail while planting.
- **The chain** IS the gameplay chain (`chainLinks` **24** links since 2026-10-13, was 12; relaxed
  with `ThresherChainLinks.IterationsFor` passes so a long rope does not read stretched), DRAWN as
  a uniform **Catmull-Rom curve** through the links (`ThresherChainLinks.Smooth`,
  `chainRenderSubdivisions` 6 segments per link — 139 drawn points) so a slack chain bends smoothly
  instead of kinking at every link. The curve passes through every link exactly. It is a **fresnel tube** —
  **`ThresherChainMaterial` / `ThresherChainFresnelShader`**. It is a LineRenderer (a VIEW-aligned
  ribbon), whose normals all face the lens, so a mesh fresnel would be flat; but a view-aligned
  ribbon is exactly a cylinder's silhouette, and across a unit cylinder seen side-on `N·V =
  sqrt(1 − x²)`, so the fragment computes the tube's true fresnel from `x = 2·uv.y − 1` (power 0.8:
  the chain is a few pixels wide at chase distance, so the rim has to cover most of it to read). It
  is drawn at the width that CUTS (`2 × chainCutRadius`). Iron body (`chainColor`, under the bloom
  threshold); the rim takes the ball's hue, `chainRimSlack` 0.35 while slack and `chainRimTaut`
  0.75 while taut (the state in which it slices). No READY lime (removed 2026-10-20, with `chainRimReady`,
  `readyMargin` and `ThresherChainSolver.PredictReelCrackSpeed`): the crack is left to feel.
- **Every state change is a quick EASE to the new colour, never a cut or a flicker**
  (`colorBlendRate` 15/s: 95% in 0.2 s, on unscaled time so a smash's turn to red lands inside its
  hit-stop): ball domain → red / lit at smash speed, the charged rim whitening, chain slack → taut, and the HUD's
  energy gauge (its own matching `colorBlendRate`). A strobing READY flicker was tried and read
  as noise (the READY cue itself is gone since 2026-10-20); the change itself is the signal. The skid trail keeps `lineMaterial` (vertex colour).
- **HUD** (`ThresherHUDController` / `ThresherHUDView`, `ThresherHUDVariant.prefab`, a variant of
  `VesselHUDPrefab`): the four-icon row Wrecking Ball · Mass Mode · Winch · Plant
  (`Tools/Build/author_thresher_icons.py`, `--check`; the art pass, §5b), a **ball-heat gauge** on the
  Charge card in the ball's colour and an **energy gauge** on the Space card (2026-10-13; it was the
  chain-out gauge): how much explosion RADIUS the chain's kills have banked
  (`ThresherExecutor.EnergyRadius01` = (energy scale − 1) / (`energyMaxDiameterScale` − 1)), iron
  when empty easing to lime when full, emptied by the blast that spends it. This gauge is now the
  only lime on the Thresher. (Field `energyGauge`, `[FormerlySerializedAs("chainOutGauge")]`; the
  GameObject is `EnergyGauge`.) Petal bars are authored (transplanted from the Squirrel's variant).
- **Camera**: `ThresherCameraSettingsSO` at `(0, 8, -55)` so the reeled-in ball is in front of the
  lens. Beyond that the executor drives the local pilot's camera (§5a).

## 5a. Camera — the ball is always in frame, and a fast spin is watched, not ridden

Local pilot only (`IsLocalPilot`: never a remote replica, never the autopilot); pose only — FOV is
the speed tunnel's (vessel rule 21) and is only READ. Dials in `ThresherConfigSO` § Camera.

- **Zoom to keep the ball in frame.** Every frame `ThresherCameraFraming.RequiredDistance` solves
  (by bisection) the smallest chase distance at which the rendered ball sits inside the view
  shrunk by `cameraFramingMargin` 1.15 and at least `cameraMinAhead` 6 u in front of the lens, for
  the camera as `CustomCameraController` actually poses it (behind and above, LOOKING AT the hull —
  a level-camera closed form zoomed out on every pitch turn). The distance is clamped to [the
  prefab's own 55 u, `cameraMaxDistance` 450 u] and eased **out at `cameraZoomOutRate` 12/s** (90%
  in ~0.2 s) and **back in at `cameraZoomInRate` 0.7/s** (half-way in ~1 s), then written through
  `SetCameraDistance`. Needed distances (harness): reeled in 38/28/12/54 u behind/abeam/ahead/
  overhead — i.e. none; let out 161/161/15/290; at full Space 232/240/15/430.
- **The zoom follows the chain's REACH, not the ball's swing.** The target is
  `max(RequiredDistance(ball), ReachDistance(chain length))`, where `ReachDistance` is what a ball
  anywhere on the chain's horizontal circle would need (sampled every 15°). Tracking the ball alone
  pumped the camera in and out at the swing's rhythm (abeam 161 u ↔ ahead 15 u at full let-out);
  now the distance moves with the winch and the ball's own position only adds (a ball looped
  overhead).
- **The follow frame turns at most `cameraMaxFollowTurnRate` 240 °/s** (`CustomCameraController.
  MaxFollowTurnRate`, a default-0 seam). The fleet's cameras are hard-attached to the hull
  (`CameraMode.FixedCamera`), so a hull that turns faster than any stick can carries the camera in
  the same frame — and hooking onto a planted orbit swings the hull up to **91° in one frame**
  (reeled in; 67° let out — measured offline by mimicking the transformer, while the rope's own
  tug turns it at most 85–131 °/s). That was the camera "getting whipped around". Below the cap the
  frame tracks the hull exactly, so ordinary flying is unchanged; a snap is spread over ~0.4 s.
- **Spectate a spin — and AIM it from the launch point** (re-cut twice on 2026-10-13: the 1.8 rad/s
  threshold still made spectators sick, then the first aim camera watched from over the pivot).
  Once a planted orbit circles at `spectateSpinRate` **0.9 rad/s (~52 °/s)** or faster for
  `spectateEngageSeconds` **0.1 s**, the camera detaches (`CustomCameraController.Spectate`) to the
  **launch camera**:
  - **Smooth in and out** (round 5). Both transitions are driven on the executor's own clock between
    poses that are NOT moving under it: ENTRY eases (SmoothStep, `spectateEnterSeconds` 0.9 s) from
    the pose the camera was actually in when the spin was detected to the launch vantage; EXIT (the
    launch, or the spin falling away) eases (`spectateExitSeconds` 0.8 s) from the vantage to the
    chase pose computed from the hull's LIVE pose and the camera's own follow offset, then snaps the
    follow frame to the hull (`SnapToTarget`) and releases the vantage. The camera's own blend
    (`spectateBlendSeconds` 0.05 s) is only the hand-over at each end, where the two poses already
    coincide. Before this, both edges were the camera's 0.6 s blend toward a MOVING target — on
    entry the chase pose still spinning with the hull, on exit a turn-capped follow frame still
    swinging onto the new heading — which is what read as rough.
  - **The ship hooks on smoothly too** (`ThresherDials.hookTurnRate` 300 °/s, `hookReturnRate` 5/s):
    see §4 "Lock".
  - **The launch point.** The aim names one point on the circle — the point whose tangent IS the aim
    (`ThresherChainSolver.LaunchRadial`: with travel normal N, the velocity at radial r is N × r, so
    the point is r = aim × N), on the circle the ship is ACTUALLY flying (its distance from the
    pivot, never the chain's length). The camera **follows behind that point ON the launch
    trajectory** (2026-10-13 round 4): the hull's own chase distance back along −aim
    (`aimCameraDistance` 0 = the camera settings' follow offset, 55 u) with **no height offset**
    (`aimElevationDegrees` 0), looking along the aim, up = the orbit's axis
    (`ThresherCameraFraming.LaunchCameraPosition`). The orbit is seen edge-on and the ship sweeps
    through the launch point in front of the lens every lap. **The aim starts as what you were pointing
    at** (2026-10-21, Garrett: "entering requires realigning to what I was pointing at"): the chase
    camera's facing on the last frame before the plant, laid into the orbit plane. A view that drops and
    comes back within the same plant resumes the aim it had. (It used to start from wherever the spinning
    chase camera faced at the cut, carried further round by its turn, so every entry pointed somewhere new.)
  - **The sticks aim, and the whole spin turns with the camera.** `ThresherCameraFraming.TurnAim`:
    stick X swings the aim at `aimYawRate` 180 °/s — the launch point slides round the circle and the
    camera swings with it; stick Y pitches aim and axis together at `aimPitchRate` 120 °/s (the hull's
    nose-down sign) and the **orbit plane tilts with it** (`ThresherChainSolver.SteerOrbitPlane`
    lays each pivot step into the plane ⟂ the aim's axis, keeping the spin's sense). `PivotSteer`
    returns zero while `IsAiming`.
  - **The launch sight** (`ThresherLaunchSight`, round 4 — it replaced the dotted line, which
    degenerates to a point once the camera is ON the trajectory). A **crosshair** at screen centre:
    every point of the trajectory projects there. Always white: the lime timing cue
    (`launchCueSeconds`, `IsLaunchImminent`) was removed on 2026-10-20 (Garrett: "we can let players get
    a feel for that"). It paid nothing anyway: every aimed launch takes the same boost (below).
    Beside it, a **zoom window shaped like the TIME petal** (the Plant is the Time ability), in the
    Serpent eyepiece's slot (top-left, 45% of screen height): a second camera looking down the same
    trajectory from the launch point, with its own crosshair, **zoomed by LT's depth** like the
    Serpent's scope — `ThresherCameraFraming.ZoomTarget` (depth past `sightZoomDeadzone` 0.25, so a
    light hold plants without zooming; the Plant engages at 5%), eased at `sightZoomResponse` 12/s
    (only a binary key needs it), FOV `sightWideFieldOfView` 50° → `sightZoomFieldOfView` **6°** (doubled
    from 12° on round 5: half the angle is twice the magnification at the zoomed end). The
    flight view is never magnified. Shared with the Serpent rather than copied: `ScopePipView` (the
    offscreen camera; gained an explicit-eye `Tick` and a `RenderAspect`) and `ScopePetalImage`
    (gained three virtual shape members; `TimePetalImage` overrides only those).
    `TimePetalGeometry` is traced off `time_petal.png`: an exact rhombus, 72° at both tips,
    width / height = tan 36° (0.727), so its render target is that aspect too.
  - **The release is timed for you.** LT up ARMS the launch (`ThresherChainSolver.ArmLaunch`): the
    ship keeps circling and leaves from the chosen point, along the aim, on the frame it would
    otherwise carry past it (the angle still to go is within that frame's angular step) — at most one
    lap later (≈ 2 s at 3 rad/s, ≈ 7 s at the 0.9 threshold). Released just before the point, the wait
    is little to none. **Every aimed launch is boosted** (2026-10-13, Garrett: "boost it out of a cross
    hair move every time instead of rewarding timing … triple the boost"): it leaves `launchBoost` **×4.8**
    the orbit's speed however long it waited for its point (`ThresherChainSolver.ArmLaunch(aim, boost)`;
    739 u/s off the 154 u/s spin cap, 2 299 u/s off the 479 u/s sling ceiling). Before, only a launch
    timed inside the 0.25 s window with **Time L5 "Perfect Release"** got ×1.6; that upgrade and its
    `ThresherStepResult.Perfect` flag are retired. A plain release (no crosshair: a slow orbit, a remote
    replica's LT edge) still leaves at the orbit's speed. **The autopilot aims too** (2026-11-02,
    `Arcade/THRESHERTIME.md` §4 "The aimed launch"): it has no camera, so under the same launch view its
    driver hands `AimAutopilotLaunch` its objective, the orbit plane is laid onto it at `aimPitchRate`
    (`ThresherCameraFraming.LayAimTowards`), and its let-go arms this same launch, boost and exit buff
    included; a local pilot's own aim always wins. The ship carries the speed
    as momentum and bleeds it back to cruise at the throttle step (`LERP_AMOUNT` 1.5/s); nothing clamps
    it (no `ModifyVelocity`, so §4.ab2's ceiling does not apply). The aim is held once armed. The ball is
    yanked along the aim; the transformer faces the hull along it (`TryConsumeReleaseDirection`) and
    grip puts the momentum on the nose. Re-pressing LT while armed does not cancel it (re-releasing
    re-arms with the same aim).
  - **The exit buff** (2026-10-30, Garrett: "come out of a dual trigger swing with a speed buff that makes the exit
    speed 3x what it would be with the current physics, this can decay over 3 seconds. this will compensate for the
    time lost staying still"); retuned the same day to **×2 over 8 s** ("lets go down to 2x, but have it decay over 8
    seconds"). For `launchExitSeconds` **8** after an aimed launch the hull TRAVELS
    `launchExitSpeedMultiplier` **×2** what the chain physics gives it, easing linearly back to ×1
    (`ThresherChainSolver.LaunchExitMultiplier`, the fleet's `ModifyThrottle` shape). It rides the fleet's output-only
    channel (`throttleMultiplier`, scaled in `ThresherVesselTransformer.ComputeExternalAcceleration` on the frame it
    is rebuilt for), so the momentum, grip and throttle step are today's; the published `Speed` carries it (trail
    spacing, the speed tunnel). **The rig is carried with it**: after each move the extra travel moves the ball, any
    pivot and every chain link with the hull (`ThresherExecutor.CarryRig`, `ThresherChainSolver.Carry`,
    `ThresherChainLinks.Carry`), and the ball's carried stretch is swept (prisms, Mass Mode's trail, enemy hulls).
    Without that the chain saw only the hull run ahead and braked the physics to its 42 u/s floor within a quarter
    second (measured at the first tuning, ×3 over 3 s: RT held 532 u today → 579 u uncarried → 1 272 u carried; RT
    released 655 → 622 → 1 570 u). At ×2 over 8 s the carried buff covers **1.67×** today's ground in its 8 s (RT held
    871 → 1 453 u), with the physics speed within 1% of today's frame for frame. Only an aimed launch (the crosshair)
    gets it (the autopilot's aimed launch included, 2026-11-02); a plain release and a remote replica's release do not. A new plant ends it (an orbit
    cannot travel faster than its own chord). Tests: `ThresherAnalogTriggerTests.ExitBuff_*`,
    `ChainLinks_CarriedWithTheHull_GainNoVelocity`; three mutations (no ball carry, no decay, links carried without
    their previous positions) each fail one. **Multiplayer, not handled:** remote peers simulate their own copy of the
    ball from the hull's replicated motion and do not know about the buff, so on their screens the ball can trail
    further behind (and re-seed beside the hull past 3 chain lengths) during the buff. **Not yet flown in Unity.**
  - **No wind-down, no lead: the launch leaves exactly on the crosshair** (2026-10-30, Garrett: "there was still some
    jerky exits. with the timing controlled to only let players go at the right time this should always feel smooth
    and accurately and consistently shoot players at their target"). An aimed launch used to wind its spin down like
    a plain release (`releaseSpinDownSeconds`): it left early along the orbit (`LaunchLeadRadians`) and the hull kept
    turning up to 30° onto the aim — 7-9° of exit drift, a path bent off the crosshair's line, and a chase pose still
    swinging under the launch camera's exit. At the launch point the orbit's tangent IS the aim, so there is no spin
    to wind down: the solver times the release (the frame the ship reaches its point), it leaves along the aim, and
    the transformer faces the hull along it at once. The wind-down stays for PLAIN releases. Measured on the shipped
    solver (`AimedLaunch_FliesTheCrosshairsOwnLine_AtAnyFrameRate`): at 30, 60 and 144 fps, RT held or released,
    normal or Time-raised spin, the ship flies within **2 u** of the crosshair's line (the line through the launch
    point along the aim) and 3° of its heading for 1.5 s. (The plant lab still leads the launch; its parity gate does
    not cover the transformer.)
  - **The launch camera's exit travels with the ship** (2026-10-30, the same "jerky exits"). The exit eased from the
    launch vantage, held still where the launch happened, to the live chase pose: the ship shot off at the boosted,
    buffed speed and the camera then swooped after it. After a launch the ease's start pose is now carried with the
    hull's travel (`ThresherExecutor.TickExit`); at the launch the vantage is already behind the ship on its line, so
    it only settles into the chase pose. Exits that are not launches (the spin falling away) are unchanged.
  - **The launch flies the crosshair's line** (2026-10-21, Garrett: "if I release the ball and keep the
    tension it doesn't always shoot me at the cross hair"). The ball is left at the old pivot (`yank` 0),
    so the chain used to swing the ship back round it: the launch fires as LT passes `letGoBelow`, with
    the trigger still most of the way down, and that depth read as a partial pull made the ball a
    sliding anchor taking ~85% of a rigid chain's pull. Measured on the shipped solver, RT held and LT
    at 0.85: the heading went **177°** off the aim within 1.5 s (LT at 0.5: 14°). Two rules in
    `ThresherChainSolver`, both held by `ThresherAnalogTriggerTests` and ported to the plant lab:
    **the line** (`OnLaunchLine`, `KeepOnLine`), in two phases: until the hauled ball trails within
    `LaunchLineTrailDegrees` 10° of straight behind, the chain pulls the ball and not the ship; after
    that it pulls as usual but only ALONG the ship's own line of flight (it can slow the ship, never
    turn or reverse it; the stick and the release wind-down still turn it), until the ball has settled
    into the tow (trailing, the ship no faster than `MaxBallSpeed`, the ball not closing on it) or
    `LaunchLineMaxSeconds` 3 have passed, or a new plant. And **the let-go latch** (`LeftTriggerLetGo`):
    LT's depth brakes and anchors nothing until the trigger eases back under `LaunchReleaseRestDepth`
    0.2, while a full pull still plants at once.
    **The second phase is round 2 of the fix** (Garrett flew round 1: "better, still getting launch at
    180 sometimes"). Off a Time-raised spin (×1.75) the boosted launch leaves at ~1 300 u/s against the
    ball's 479 u/s cap: a rigid chain brakes the ship from 1 263 to its 42 u/s floor in 0.45 s, the ball
    overtakes it and swings across, and a line that let go when the ball first trailed left the ship
    **55°** off (30° with the along-line rule but the early end). Measured at the shipped dials, chain
    harness stand-in pilot with grip: every LT depth, RT rigid or slack, normal or Time-raised spin,
    stays within **1.9°** of the aim. Where the "180" came from is a measured guess, not a repro: the
    in-editor pilot has a real hull and grip, so a case this model misses can remain.
    **Known feel cost, not a fault** (a decision for the owner): with RT held the rigid chain spends the
    ×4.8 launch boost in under half a second and the ball overtakes and leads the ship at rest length
    (it decelerates with the ship); with RT released the slack chain swings the ball round like a
    pendulum. Both now leave the ship's line alone.
  - It re-attaches once the ship has launched, or if the spin falls under `spectateReleaseFraction`
    0.75 of the threshold, or (analog) RT slackens under `letGoBelow`, for `spectateDropSeconds` 0.25
    (an armed launch still fires at its point). The grace is 2026-10-21's: a trigger held "at 100%"
    sags under 0.9 for a tenth of a second now and then, and each sag dropped the view and brought it
    back re-eased, which read as the view flickering in and out. At the shipped dials every orbit
    at its cap spectates (reeled in at cruise 3.2 rad/s, let out at its cap 1.1); only a let-out orbit
    hooked on at the crawl floor (0.3 rad/s) is ridden until it spins up. Below the threshold the old
    behaviour stands: the sticks lean the orbit at `pivotSteer` and LT releases on the tangent at once.
- **No trail while the crosshair is up** (2026-10-13). A spin circling in front of the lens walled its
  own launch path in prisms, so the hull's trail pen is held UP for exactly as long as the launch view
  is (`ThresherExecutor.LaunchViewUp` → `VesselPrismController.SetSpawnerPaused`, the Fold's lever: it
  gates prism creation only, never the spawn loop, written on edges because the pen is one last-writer
  flag shared with the cell's spawner pause and the painting toys). `LaunchViewUp` is the camera's old
  engage/release rule moved into `StepChain`, so it is simulated on EVERY peer from the chain's own state
  and every machine pauses the same trail; the owner's camera now switches on its edges, so crosshair
  on == trail off by construction. The trail comes back on the launch frame (the plant ends). Mass
  Mode's ball trail is untouched (it lays only off the plant anyway).
- **Snap aim — both triggers pulled fast** (2026-10-30, Garrett: "when we pull both triggers fast we want to be
  able to aim and shoot ourselves like Marvel's Thor … the transition to spinning and aiming is preceded by the ball
  receiving friction and the cord receiving stiffness … a disorienting weakness"). A fast pull passes through every
  partial depth on its way to full, and for those frames the brake and the sliding anchor do what they do for a
  partial pull: the ship is bent off its line (measured on the shipped solver, chain harness pilot: 0-14° by the
  frame the plant begins, most when the pull starts mid-turn). The plant's hook and spin then rode the chase camera
  round for the 0.35-0.6 s the launch view takes to qualify (the chain's rigidity slew, the spin threshold, the
  engage delay), and the view eased it back. `ThresherSnapAim` (pure, `Controller/Vessel/ThresherSnapAim.cs`):
  - **The snap.** LT leaving rest (`snapAimRestDepth` 0.1) and LT and RT both reaching `fullPull` within
    `snapAimSeconds` **0.25 s**. RT already held counts (the decision is the frame both are full). A slow squeeze, a
    brake feathered and then committed, or RT arriving after the window is not a snap and plants exactly as before.
    0 turns it off. A phone's both-thumbs-off (§1 "On a phone") reads as both full, so lifting both thumbs in quick
    succession is a snap too.
  - **The aim** is the hull's FLIGHT DIRECTION (its velocity) on the last frame LT was at rest — before the pull
    touched the ship — and the orbit plane is TILTED onto it (`ThresherCameraFraming.PitchAim`, at `aimPitchRate`
    120 °/s so the circling ship is never re-laid in one frame), so the crosshair is that line itself, pitch included,
    not its shadow on the orbit. (The slow path keeps the camera's facing at the plant, laid into the orbit plane.)
  - **The camera holds it.** From the snap, the camera stops riding the hull and eases into the launch camera along
    that line at once (the same ease, `spectateEnterSeconds`); the world stays still while the ship hooks on and
    spins up in front of it. The **crosshair and the aimed release still wait for `LaunchViewUp`**: a let-go before
    the view qualifies is a plain release on the tangent, as before. The hold ends when the view takes over (it never
    comes back after), when either trigger falls under `letGoBelow` for `spectateDropSeconds`, when the plant ends,
    or after `snapAimHoldSeconds` 1.5 s; then the camera eases back to the chase pose.
  - **The sticks ease in, never drop out.** A pilot who snaps mid-turn still has the stick over, and the aim turns at
    180 °/s. A first cut latched the sticks until they centred; Garrett flew it the same day: "it sometimes disengages
    the controls when they should smoothly transition to aiming with the joysticks. i had to return it to home position
    and move the sticks again". Now every aim (snap or not) ramps the sticks' authority in from 0 to full over
    `aimStickEaseSeconds` 0.3 s (`ThresherCameraFraming.AimStickAuthority`, SmoothStep): a held stick starts aiming on
    the first frame and reaches full rate by 0.3 s. During the aim the sticks never lean the orbit.
  - **The physics is untouched**: the snap only READS the depths and the hull's velocity, so every partial pull flies
    exactly as it did and every peer simulates the same chain. It changes only the local pilot's camera and the aim it
    seeds (already local). The plant lab does not model it.
  - Tests: `ThresherAnalogTriggerTests.Snap_*` and `PitchAim_*` fly it with the real solver (the chain harness runs
    them offline); five mutations of the rule (no window, the heading read at the plant, no hand-over to the view, no
    latch, no drop) each fail one. **Not yet flown in Unity.**
- **Analog triggers** (shipped 2026-10-13): the camera switches only with the ball STOPPED and LT and the
  chain's rigidity both at `fullPull`; RT eased below `letGoBelow` hands it back unless a launch is armed.
  The entry keeps the camera's own turn and glides it to a stop over `spectateCarrySeconds` 0.35 (the old
  entry eased from a still pose, so a camera turning at up to 240 °/s stopped turning in one frame). Since
  2026-10-21 the carry moves only the ease's start pose; the aim is what the pilot was pointing at (above). The follow frame also limits its angular ACCELERATION to
  `cameraMaxFollowAngularAcceleration` 1 500 °/s² (`CustomCameraController.MaxFollowAngularAcceleration`,
  default 0 for every other vessel). LT is at a full pull whenever the launch view is up, so its depth can
  no longer zoom the Time-petal sight: with analog triggers the sight stays wide (§9). **On a phone**
  (2026-10-21) both thumbs off a planted spin are the full pull, the tilt aims, and a thumb back down launches
  (§1 "On a phone").
- **The camera seam** (`CustomCameraController.Spectate` / `SpectateBlendSeconds` /
  `SpectateView`): applied as a BLEND over the settled follow pose, before shake and the portal
  carry; the follow pose is kept separately while blended so the chase smoothing never chases the
  vantage. Null (every other vessel, always) is a no-op: the blend stays 0 and no follow line runs
  differently. Cleared on a follow-target change; a teleport cuts the blend. `MaxFollowTurnRate`
  likewise: 0 for every other vessel (the frame IS the target's rotation), cleared on a
  follow-target change, reset on a teleport and by `SnapToTarget`.
- **Hand-back**: `OnDisable` / `OnDestroy` / losing local pilot / disabling `cameraFraming` clear
  the vantage and the follow-turn cap and restore the prefab's distance.

## 5b. Its own vessel — the shark hull, the swim, the ball, the icons (2026-10-13)

### The hull model (2026-10-18)

**A real FBX since 2026-10-18** (`Assets/_Models/Vessel Models/Thresher.fbx`, new guid
`7afd7f83…`, built by `/vessel-model` from `Tools/Build/vessel_model/specs/thresher.py`;
`build.py thresher --check` is its drift gate; sheet `Docs/VesselModels/sheets/thresher_after.jpg`).
It replaced the procedural placeholder described below, which the owner judged "terrible even as
placeholders" (2026-10-17) along with every other C# runtime hull. Like the Butterfly it has NO
artist file behind it, so it is built to the fleet convention for a new vessel and to the fleet's
look: a SPACESHIP inspired by the thresher shark, not a shark costume.

| | |
|---|---|
| Nodes | mesh `mesh`, armature `rig` (preset `zup`: Blender nose -Y, up +Z, pilot's left +X) |
| Bones (heads at the placeholder's hinges) | `hull` (root); `wing.L` / `wing.R` at the pectoral roots, Unity (∓0.475, -0.220, 0.748); `tail` at the peduncle hinge (0, 0, -2.2); `tail.2` → `tail.3` → `tail.4`, the whip's three segment hinges on the placeholder's lobe curve (`LobePoint(k/3)`: the fork (0, 0.02, -2.7), then (0, 0.524, -3.789), (0, 1.118, -4.831)); `hitch` (child of `tail.4`): the tow shackle just past the whip's tip, hung back and 30° down like a towing eye (moved from the placeholder's `HitchCenter` under the fork on 2026-10-18, Garrett: "the thresher cord should begin at the tip of the tail") |
| Size | snout to whip tip 8.14 (placeholder 8.06), 3.62 across the wing tips (3.52), 2.63 tall (2.54): within 4%, so the 1.6 × 1.4 × 5.2 body box, the 2.2 × 1.9 × 5.8 hitbox, the jets and the 55-unit camera keep what they were tuned to |
| Slots | Domain (the dorsal blade, the whip's trailing blade, two sunk saddle plates each side of the spine, the flank trim lines, the wing panels, the tow ring, the nacelle and tail-collar trims: 18% of the surface), Body (gunmetal), Window (the sensor eyes, the canopy, the snout sensor), Engine (the gill louvres, the nacelle mouths, the chin intake's throat, the wing and whip-tip lights) |
| Morphs | Charge (the dorsal blade stands 1.55× and the whip's blade widens) 6.1%, Mass (hull, nacelles and peduncle fatten, the tow shackle swells 1.9×, the wings ride out — Mass Mode) 4.1%, Space (the whip's last segment telescopes 1.7×, the wings reach 1.18× along their span) 9.5%, Time (wings sweep back and spread, dorsal and whip rake back) 6.3% of the diagonal |
| Takes | none drive it — `ThresherAnimation` poses the bones in code; `beatleft`, `beatright`, `curl` (planted, toward a ball on the right) and `flare` (wings brake down) are documentation poses for the sheet and the studio (the beat poses describe the swim retired 2026-10-19; the runtime tail now hangs along the cord) |
| Budget | 9,100 triangles, 4,646 vertices |

**Clade → ship**, part by part: the shark body is a lofted gunmetal predator hull whose countershading
boundary is a domain trim line down each flank; the snout is a sensor ram with a cyan tip; the huge eye
is sensor glass in a dark bezel, with a low cockpit canopy on the back behind it; the gill slits are
five glowing intake louvres per side on a dark plate; the mouth is a chin intake with a glowing throat;
the dorsal fin is the domain-coloured stabiliser blade with a dark leading-edge spar; the pectorals are
swept, drooped wings on hinge fairings with sunk domain panels and lime nav lights; the pelvic fins are
two engine nacelles on the rear flanks whose glowing mouths sit where the prefab's two `VesselJet`s already
are; the second dorsal and anal fins are small stabilisers; the caudal peduncle is the tail-boom root
behind a mechanical joint collar; the lower caudal lobe is a ventral skeg; the upper caudal lobe — the
read — is the whip, a three-jointed boom with a dark spar, a domain blade, a knuckle at every joint and a
lime light at the tip; and the chain leaves through a tow shackle (a domain ring on a clevis and pin) at the
TIP of the whip (2026-10-18, Garrett: "the thresher cord should begin at the tip of the tail"), so it rides
every swing of the whip and the element morphs carry it with the tip.

**Integration is by NAME, not by fileID** (an FBX's sub-object fileIDs cannot be derived offline), all
written by `author_thresher_assets.py` (`--check` validates it): `ThresherHull` keeps its Transform and the
two jets and now holds the model instance in place of the placeholder's MeshFilter / MeshRenderer /
`ThresherHullBuilder`. `ThresherAnimation` resolves the bones by name (`tail`, `tail.2`–`tail.4`,
`wing.L`, `wing.R`; the placeholder's `ThresherTailBase`, `ThresherLobe0`–`2`, `ThresherPectoralL/R`
still resolve, so either hull is posed), banks `ThresherHull` (its new `hullRoot` field), poses
every part in the hull's frame onto the rest captured there, and finds the SkinnedMeshRenderer
(`updateWhenOffscreen`); the element morphs are the model's blend shapes, driven by `VesselAnimation` by
name, and the builder's morph push runs only while a prefab still carries the builder. `ThresherExecutor`
draws the chain from the model's `hitch` bone (or the builder's ring), plus the shackle's own blend-shape
travel (read once from the mesh: Space telescopes the whip, Time rakes it, and the bone does not move with
either), eased out over the drawn points that cover twice the offset so the curve leaves the tip cleanly.
Drawing only: the gameplay chain, its sweep and its physics still hang from the ship's centre. `VesselCustomization` paints the hull,
which resolves to the model's SkinnedMeshRenderer, and names `GreenAccentVesselMaterial` (the model's
`Domain` slot, remapped by the `.meta`) as the material the domain colour replaces. **Hull fusion**: the
asset now HAS a hull mesh (readable), so the four `CrystalHullFusionConfig` entries are no longer
"runtime-generated"; they carry no bake yet (the bake test reports that as inconclusive and the runtime
solves on a worker) until `FrogletTools > Vessels > Wiring > Bake Crystal Hull Fusions` is run in the editor.

**One sign fix rode with it.** `ThresherSwimMath`'s yaw is positive toward the pilot's RIGHT (its steer
term is negative so a right turn swings the tail LEFT, "out of the turn"; its curl and crack are positive
toward a ball on the right), but Unity's `Euler(0, +a, 0)` carries a part that trails its pivot to the
LEFT. So the procedural tail swung INTO a turn, curled and cracked AWAY from a planted ball, and the
body's counter-sway moved with the tail instead of against it. Nobody had opened the hull in Unity, so
nobody saw it. `ThresherAnimation` now turns the chain by `-yaw`; the math, its tests and the harness are
unchanged. *(Moot since 2026-10-19: `ThresherSwimMath` now works in Unity's own convention throughout and
aims at the cord's real direction, so no side sign is carried by hand; see "The tail is the last links of
the cord" below.)*

**The procedural placeholder** (`ThresherHullForm`, `ThresherHullBuilder`, `thresher_hull_harness`,
`ThresherHullFormTests`) stays in the tree until the owner accepts the
model, then it is retired. Its description follows, kept because its numbers are the model's contract.

The Thresher was a text clone of the Squirrel and flew its model, its animation controller, its jets
and a placeholder icon row. The own-vessel pass replaced every one of them. All of it is authored by
script and proved offline; nothing is hand-edited YAML.

**The placeholder hull, 2026-10-13 → 2026-10-18** (`ThresherHullForm` — pure — emitted by `ThresherHullBuilder` on a `ThresherHull` child of
the root, the `StoatHullForm`/`StoatHullBuilder` shape): a thresher shark cut from flat facets like the
HyperSea's prisms. A six-sided fuselage lofted from a pointed snout through a girth station a third of
the way back to a slim peduncle (4.4 u), a swept **dorsal** fin, two drooping **pectorals**, a small
lower caudal lobe and — the animal's signature — an **upper caudal lobe as long as the body** (3.6 u),
curving up and back like a scythe, in three hinged segments. The chain leaves through a **hitch** ring
under the tail fork, so the ball reads as the end of the shark's whip (the executor DRAWS the chain from
`ThresherHullBuilder.HitchWorldPosition`, eased over the first link; the gameplay chain still hangs from
the ship's centre). Snout to scythe tip 8.1 u, 3.5 u across the pectorals — the Squirrel's size.
**Domain colour** (material slot 1, painted by `VesselCustomization`): the dorsal, the eyes, the
scythe's trailing **blade** (40% of its chord) and the hitch. **Element morphs** (one set of floats per
element, baked base + four extremes like the Stoat's): Charge — the dorsal stands 1.8× and the blade
widens; Mass — the body thickens 1.42× and the hitch swells; Space — the scythe draws out 1.45× (reach);
Time — the pectorals spread 1.5× and sweep back.

**The tail is the last links of the cord** (`ThresherAnimation`, on the root's VesselAnimation fileID; the
math is `ThresherSwimMath`, pure; since 2026-10-19, Garrett: "remove the tail wiggle when flying. let the
tail more naturally sway as though it is the last links of the cord. it seamed a bit glitchy in the mobile
test"). The chain leaves from the whip's tip, so the tail hangs along it: `CordBend` aims the tail at a
point 12 u down the gameplay chain (`ThresherExecutor.TryGetCordPoint`), each joint takes `(j+1)/n` of that
bend (so the last segment, where the chain leaves, lies along it; up to 110° sideways and 50° up or down),
and every joint follows its share on a **damped spring** (2.4 Hz at the peduncle to 1.2 Hz at the tip,
damping 0.45) that also **lags behind the hull's own turns** (the peduncle keeps 20% of where it pointed in
the world, the tip 85%). Towed straight, it lies straight; a turn drags it (~12° at the tip in a 120 °/s
turn), it sways back past straight when the turn ends and settles; planted, the ball sits beside the hull
and the tail swings round to it. A cord swinging round AHEAD of the hull fades out instead of flipping
sides. The springs integrate in ≤ 1/120 s sub-steps and clamp a frame at 0.1 s, so a phone at 30 fps poses
the same tail as a PC at 144. **The beat is gone**: until 2026-10-19 the scythe beat side to side as a
travelling sine wave (0.55 → 1.1 beats/s, ±39° at the tip), the body counter-swayed with it, the stick
swung the tail 34° out of a turn and a planted ball curled it 48°; the cord now does all of that. The
segments are siblings posed as ONE chain (`PoseChain`, absolute rotations), so a bend never opens a joint.
The stick banks the hull 22° into a turn and twists the pectorals like ailerons, both eased (10/s): the
base calls `Idle()` with centred sticks the frame a touch lifts, which used to snap the bank flat. The ball
drives the rest: planted (Pivot), the hull **banks into the orbit** (34°, growing with the spin); while the
ball **stops** (Skidding) the pectorals **flare** down 40° like brakes; a new smash in the combo, the ball
turning red-hot, or a launch **cracks** the tip with a 600 °/s kick toward the ball that its spring brings
back. The ball's side is held until the ball is clearly across (towed on the centreline, a bare sign
flickered). Transforms only — the morph is the model's blend shapes (the builder's vertices on the
placeholder). The chain's yaw sign was fixed on 2026-10-18 (see "The hull model" above).

**Rings** (2026-10-19): `ThresherExecutor` implements `IRingThreadProbe` (the ball's position, and an
epoch bumped on every re-seed), and each ring system samples it beside the hull with a
`RingThreadProbeSample` (`Controller/Arcade/Racing/RingThreadProbe.cs`): `GateRaceController` (every gate
race, Thresher Time included), `CrystalRaceRing` (Skim Race) and `ModePreviewGateCourse` (the arcade
previews). A ring is threaded by the hull's segment OR the ball's, the same mouth test, one credit a
frame; a re-seed (respawn) or a step past `maxPlausibleSpeed` threads nothing. `RingThreadProbeTests`.

**Toys** (2026-10-20, Garrett: "lets flip things so the wrasse does not activate toys, but the thresher flail
does"): `ThresherExecutor` is an `ISwitchThreadProbe`, so the ball also trips the Toybox's toys. `Toy.Update`
samples the local hull's probe and fires a toy when the ball's segment passes through its trigger sphere; the
toy re-arms once the hull AND the ball are clear of it (`Docs/ToySystem/ARCHITECTURE.md`, "The switch"). Swing
the flail through a toy's ring and it fires, as a hull flying through it does.

**Colliders and jets**: the Squirrel FBX's two box colliders and `ImpactCollider` went with it;
`ThresherBody` (box 1.6 × 1.4 × 5.2 + `ImpactCollider`, layer Default) and `ThresherHitbox` (trigger
2.2 × 1.9 × 5.8, layer Ships) are the shark's. Two of the four jets ride the hull flanking the peduncle,
pointing back, plume `(1.65, 1.65, 0.3575)` (the fleet formula `(0.6, 0.6, 0.13) × |followOffset.z| / 20`
at the camera's 55); the Squirrel's sideways-steering `DriftJet` is gone from them; the other two are
removed. **Hull fusion**: the hull is generated at runtime, so the four `CrystalHullFusionConfig`
entries carry no bake and solve on a worker (`CrystalHullFusion.Prewarm`, the Stoat's path); the four
Squirrel-keyed bakes were deleted.

**Icons** (`Tools/Build/author_thresher_icons.py`, `--check`): bold white glyphs drawn at 8× and
downsampled, the house language — Wrecking Ball (the morning star on its chain, cracking a prism, the
whip's arcs behind it), **Mass Mode** (the ball laying a growing row of prisms — the Heavy Iron weight it
wore was never what the ability does; the file was renamed `Thresher_MassMode.png` with its guid kept),
Winch (a chain hauled round a drum), Plant (the ball as the pivot, the hull swinging on its orbit). The
**card icons** (`SO_Class_Thresher.IconActive/IconInactive`, which reused the Wrecking Ball glyph) are now
renders of the shark hull in the house card look. Since 2026-10-18 they are rendered from the MODEL by
`Tools/Build/vessel_model/render_cards.py Thresher` (`--check`), which also writes the large, silhouette and
hangar-preview images and wires them into the class asset; the placeholder-era `render_thresher_card_icon.py`
was retired with it, because it drew the procedural hull over them.

**The parts pass (2026-11-07, `Tools/Build/icon_kit/specs/thresher.py`):** the four cards are now drawn from the
real shark (`Thresher.fbx`, its whip tail cut where the chain takes over) in parts seated under each slot icon of
`ThresherHUDVariant.prefab`; the slot sprites above stay as the holders' sprites, transparent. `ThresherHUDView.
RefreshParts` paints them from the ball's live state (`IsHot`, `InMassMode`, `RightTriggerDepth`, `IsPivoting`) and
the upgrades: Wrecking Ball (white ball and a standing rival prism; red-hot ball, split prism and blast at smash
speed; Magnet's field arcs at Charge 5), Mass Mode (the ball in the domain laying a solid row; white and faint while
breaking; Armoured Trail's shield rims), Winch (a sagging chain released, a straight one and the ball's swing pulled;
Breaker's super-shielded prism at Space 5), Plant (the shark on its orbit round the ball, solid with the chain while
planted). The omni card is `Core/Thresher_Windmill.png`. The Space plate fills toward the pilot's domain, no longer
the CTA lime.

**Authored by** `Tools/Build/author_thresher_assets.py` (idempotent; `--check` validates the shipped
prefab — no Squirrel FBX / DriftJet / Manta animation left, the hull, colliders, paint, animation and two
jets wired, zero dangling local references, the fusion entries bake-free — and `--self-test` proves six
negative controls fire). **Proved offline** by `Tools/Build/thresher_hull_harness` (Roslyn, the shipped
`ThresherHullForm` / `ThresherSwimMath` / `ThresherBallForm` RUN against a math stub): every face of the
hull and the ball wound outward (a parity-ray test inside each closed piece), the scythe continuous and
3.6 u along its curve, every element moving the hull, blend at one weight = that extreme, baked bounds
holding all 16 weight corners, the bending tail never opening a joint and never moving flying straight,
the tail laid along a side cord identically at 30 and 144 fps, a cord ahead not followed, a turn swaying the
tail and settling, the ball a core plus twelve evenly
spread spikes. `ThresherHullFormTests` (edit mode) asserts the same.

## 6. Flight model hooks

`ThresherVesselTransformer : VesselTransformer` overrides seams only, never `MoveShip`. Two seams
were added to `VesselTransformer`, both **default-off and bit-identical** for every other vessel:
`ComputeExternalAcceleration` (default `Vector3.zero`; here: step the chain, return the rope's
delta-v, and turn the hull with the tug so grip does not erase it) and `NoseConvergence` (default:
the drift expression it was extracted from; here: 0 while planted). Also `ComputeNoseAcceleration`
(0 while planted), `RotateShip` (face the orbit tangent; snap onto it on release) and `Update`
(skip the frame during a multiplayer hit-stop; poll the analog triggers before the hull moves). Since
2026-10-13 also: `hullFollowsPlantedVelocity` (planted, the hull turns with the frame's own velocity change
after the move, as towing does — it used to face the PREVIOUS frame's velocity and not turn at all on the
frame a plant began); and `releaseSpinDownSeconds` 0.3 (leaving an orbit, the hull keeps turning about the
orbit's axis and eases to a stop, capped at `releaseSpinDownMaxDegrees` 30°, instead of stopping dead; since
2026-10-30 plain releases only — an aimed launch leaves with no lead, exactly along the aim, §5a). These are the Gibbon prototype's seams
(`cece/hopeful-bardeen-rmqhmd`, 720507e), re-cut; whichever branch lands second adopts the other's.

## 7. Networking

None of its own. Press and release round-trip through `R_VesselActionHandler`, so every peer runs
the same chain from the same inputs and the hull's replicated motion; scalings and upgrades use the
replicated level and unlock bits. A hull whose transformer is off is stepped by
`ThresherExecutor.LateUpdate` from its observed motion. Peers can disagree on a marginal hit by a
frame of drift. Untested in MPPM.

**Analog triggers do not replicate.** Only the press and release edges travel, so a remote copy reads
every press as a full pull: a guest sees the host's ball stop at the press instead of sliding on a partial
pull, and a slack or half-rigid chain as rigid. The owner decides every hit, so scores agree; the remote
ball and chain can look different during a partial pull. Replicating the two depths (two bytes a frame)
is the fix.

## 8. Files

| File | What |
|---|---|
| `Controller/Vessel/ThresherChainSolver.cs` | Pure physics, `ThresherDials` (the defaults), `ThresherChainLinks` |
| `_Models/Vessel Models/Thresher.fbx`, `Tools/Build/vessel_model/specs/thresher.py` | The hull MODEL since 2026-10-18 and the spec it is built from (`build.py thresher --check`; §5b) |
| `Controller/Vessel/ThresherHullForm.cs`, `ThresherHullBuilder.cs` | The procedural placeholder hull (off the prefab since 2026-10-18; kept until the model is accepted): pure geometry + element morph set; the emitter (§5b) |
| `Controller/Animation/ThresherAnimation.cs`, `ThresherSwimMath.cs` | The tail hanging along the cord (springs, hull-turn lag), bank, pectorals, ball-driven orbit bank / flare / crack (§5b) |
| `Controller/Arcade/Racing/RingThreadProbe.cs` | `IRingThreadProbe` / `RingThreadProbeSample`: the ball threads race rings as the hull does (§5b) |
| `Controller/Vessel/ThresherBallForm.cs` | The morning-star ball mesh (§5) |
| `Tools/Build/author_thresher_assets.py`, `Tools/Build/thresher_hull_harness/` | The prefab pass (`--check`, `--self-test`); the offline geometry/swim/ball harness |
| `Tools/Build/author_thresher_icons.py`, `Tools/Build/vessel_model/render_cards.py` | Ability icons; class card images rendered from the model |
| `Tests/Editor/ThresherHullFormTests.cs` | Hull parts, accents, morphs, bounds, the tail chain, the ball |
| `Controller/Vessel/ThresherVesselTransformer.cs` | Seam overrides |
| `Controller/Vessel/VesselTransformer.cs` | + `ComputeExternalAcceleration`, `NoseConvergence` (default-off) |
| `R_VesselActions/Executors/ThresherExecutor.cs` | Ball sweep, chain cut, explosions, upgrades, feedback, visuals |
| `R_VesselActions/Data Containers/ThresherActionSO.cs` / `ThresherConfigSO.cs` | Trigger routing; every dial |
| `UI/Controller/ThresherHUDController.cs`, `UI/View/ThresherHUDView.cs` | HUD pair |
| `_Prefabs/Spacevessels/Thresher.prefab`, `_Prefabs/UI Elements/VesselHUD/ThresherHUDVariant.prefab` | Hull (born a Squirrel clone; its own shark hull since 2026-10-13), HUD |
| `_SO_Assets/VesselActions/Thresher/*.asset` | Config, Winch, Plant, Mass Mode and (phone) Touch Launch actions |
| `_SO_Assets/Effects/Effect Containers/{Vessel,Skimmer}Containers/Thresher*.asset`, `Skimmer Prism Effects/ThresherSkimmerBoostPrismEffect.asset` | Forked containers (§3) |
| `Resources/ElementalAbilityMaps/Thresher.asset`, `_SO_Assets/Classes/SO_Class_Thresher.asset`, `_SO_Assets/Camera/ThresherCameraSettingsSO.asset` | Map, class, camera |
| `_Graphics/Icons/AbilityIcons/Thresher/`, `_Graphics/CardImages/Thresher*.png` | Ability icons (art pass); class card icons |
| `R_VesselActions/Executors/ThresherLaunchSight.cs`, `UI/View/TimePetalGeometry.cs`, `UI/View/TimePetalImage.cs` | The launch sight: crosshair + Time-petal zoom window (§5a); reuses `Utility/ScopePipView.cs` and `UI/View/ScopePetalImage.cs` from the Serpent |
| `Controller/Camera/CustomCameraController.cs` | + `Spectate` vantage seam (default null) and `MaxFollowTurnRate` follow-frame cap (default 0), §5a |
| `ImpactEffects/EffectsSO/Vessel Crystal Effects/ThresherWindmillByCrystalEffectSO.cs`, `_SO_Assets/Effects/Vessel Crystal Effects/ThresherWindmillByCrystalEffect.asset` | The omni-crystal windmill (§2c), wired into `ThresherImpactorDataContainer.vesselCrystalEffects` |
| `_SO_Assets/VesselActions/Thresher/ThresherMassModeAction.asset` | `ThresherActionSO` `control: MassMode`, bound to `Button1Action` in the prefab's shared map (§2b) |
| `_Graphics/Materials/Shaders/ThresherBallFresnelShader.shader`, `_Graphics/Materials/ThresherBallMaterial.mat` | The ball's fresnel look (§5) |
| `_Graphics/Materials/Shaders/ThresherChainFresnelShader.shader`, `_Graphics/Materials/ThresherChainMaterial.mat` | The chain's fresnel tube (§5) |
| `Tests/Editor/ThresherAnalogTriggerTests.cs` | 20 tests on the analog path (partial pull never plants, full-pull stop with no single-frame stop, let-go mid-stop keeps the ball's speed, slack vs rigid reach, reel-in spins up, slew, ambiguous plant swept over 80 turn patterns, 30 fps stability, armed launch with/without a lead, the launch line, analog off is inert, and six `Touch_*` on the phone's both-thumbs-off launch, §1); run offline by the chain harness too |
| `Controller/Vessel/ThresherTouchLaunch.cs`, `_SO_Assets/VesselActions/Thresher/ThresherTouchLaunchAction.asset` | The phone's aimed launch (2026-10-21, §1 "On a phone"): both thumbs off a planted spin read as both triggers full; the action is `ThresherActionSO` `TouchLaunch`, bound to `IdleAction` in the prefab's touch map only |
| `Docs/Studios/ThresherPlantLab.html`, `Docs/Studios/THRESHER_PLANT_LAB.md`, `Tools/Build/thresher_plant_lab/` | The lab the analog triggers graduated from, and `parity.cjs` (lab ↔ C# frame parity on both paths, asset ↔ lab preset) |
| `Tests/Editor/ThresherChainSolverTests.cs`, `Tools/Build/thresher_chain_harness/` | 56 tests (solver, planted steering, hook-on, windmill, chain smoothing, camera framing, reach envelope, launch camera on the trajectory, sight zoom, armed + boosted launch, steered plane, magnet); offline runner + feel table. `Tests/Editor/TimePetalGeometryTests.cs`: the traced Time petal |

Registered in `Vessel Prefab Container`, `DefaultNetworkPrefabs` (own `GlobalObjectIdHash`
1887398589), `ToyVesselRoster.Default`, `CrystalHullFusionConfig` (no bakes: a runtime hull, §5b) and
`SO_Classlist_All` / `_Classes`. Still the Squirrel's: the skimmer prefab's tuning, `DriftAudioController`
(class-gated to the Squirrel, so inert here) and the two `VesselTail` instances.

## 9. Known weaknesses

- **Analog triggers (2026-10-13), open items.** (1) The launch sight no longer zooms: LT is at a full pull
  whenever the launch view is up — the zoom needs a new input (decision needed). (2) A keyboard, mouse or
  touch press is a full pull, so those players always slam (the stop curve and the 2/s rigidity slew are
  what keep a slam smooth). With RT unheld the chain rests SLACK on every device, not rigid at rest length
  as the digital Thresher's did. (3) Depths do not replicate (§7). (4) One frame where the hook hands over to the
  elastic orbit still dips the turn rate (~128 → 75 → 133 °/s), worth 2 200–3 900 °/s² on the catch column;
  blending the hook's per-frame step into the orbit's chord is the next lab round. (5) Dropping the winch: a
  towed ball reaches only ~33 u with RT released (the winch let it out to 140 u).
- **The Plant (the Time ability) jolts in five places**, each a value that changes in one frame: the
  ball is pinned at ~63 u/s (the taut rope cancels the skid), the hook snaps into a 300 °/s turn, the
  spectate camera freezes mid-turn, the planted wind-in whips the hull to ~1 100 °/s, and on release
  the spin stops dead and the ball is yanked. Measured, with seven smoothing approaches scored, in the
  **Thresher Plant Lab** (`Docs/Studios/ThresherPlantLab.html`, write-up
  `Docs/Studios/THRESHER_PLANT_LAB.md`). Not changed in the game until the designer picks.
  Round 2 (analog triggers) also turned up two issues in the digital Thresher, both handled in the
  shipped analog configuration (2026-10-13): (1) while planted, `RotateShip` ran before the move, so the
  hull faced the PREVIOUS frame's velocity and did not turn at all on the frame a plant began — fixed by
  `hullFollowsPlantedVelocity` (on in the asset); (2) planting with the ball dead astern read the orbit's
  direction from a near-zero sideways velocity in `BeginPivot` (or `AnyPerpendicular`'s world-axis
  fallback), so the spin's direction and plane could be arbitrary — the analog stop orbits in the hull's
  turning plane, the way the ship is turning (`AnalogBeginStop`). The digital path (`analogTriggers` off)
  keeps (2).
- A turn throws the ball outward, so hits land on the side away from the turn.
- With the chain let out the ball falls slack in any steady turn (0.38–0.54× smash): only the reel
  (or the plant) heats it. Shorten `maxLen` if a let-out whip should work on its own.
- The chase camera can sit well back (up to ~240 u at full Space) whenever the chain is out and the
  ball trails behind; the ball then sits low in the frame, between the lens and the hull.
- **Vessel hits are decided on the owner of the Thresher**, from that machine's copy of the ball;
  a peer whose copy has drifted by a frame sees a hit it did not simulate (the score and the petals
  still arrive through the authoritative path). Untested in MPPM.
- **The sight window is a second full render of the arena** at 30 Hz (`ScopePipView`), as the
  Serpent's is, but only while a spin is spectated by the local pilot.
- **The phone's aimed launch (2026-10-21) is not yet flown on a phone.** Its hold is decided on every peer from the
  replayed Plant release and IdleAction press (in that order on one frame, §1 "On a phone"); if a peer ever
  receives them more than one poll apart it lets its copy of the ball go while the owner holds it (the same
  remote-ball gap as the aimed launch below). The tilt's neutral is the phone's pose when the last thumb lifted,
  so a pilot who lifts with the phone already tipped aims from there. The Time-petal sight does not zoom on a
  phone either (LT reads a full pull).
- **The aimed launch is decided on the OWNER.** The aim, the steered plane and the armed launch are
  the local pilot's camera state and do not replicate. The hull's pose does, but a remote peer runs
  the plain release the moment LT comes up, so its copy of the ball is let go while the replicated
  hull keeps circling to the launch point — the remote ball and chain can look wrong for up to a lap.
  Replicating the armed aim (one Vector3 with the release) is the fix. Untested in MPPM. Since every
  aimed launch is boosted ×4.8 (2026-10-13) the gap is wider: the remote copy's ball is yanked at the
  orbit's speed while the owner's leaves at ×4.8 — the hull's replicated pose is right, the remote
  ball's yank is not.
- **Time L5 is an open slot (design needed, 2026-10-13).** "Perfect Release" was the timing reward, and
  the timing reward is gone: every aimed launch takes the boost. Its gate is deleted (rule 26), the map's
  `UpgradeLabel` is empty, so a Time-5 Thresher gains nothing — but `IsUpgradeActive(Time)` still flips
  and the HUD's Time card still shows the upgrade. Not invented here (the vessel skill's design gate).
- **Thresher Time is not cut for the boosted launch.** Its ladder is cut against the UNBOOSTED 479 u/s
  sling ceiling (THRESHERTIME.md §3); a boosted ceiling launch leaves at 2 299 u/s, whose 120 °/s circle
  (~1 100 u) is wider than the course shell. Only the detection clamp moved (1600 → 4600 u/s). Whether
  the mode wants the boost, a lower cap, or a re-cut is a design call.
- **The launch view (and so the trail pause) is simulated per peer from replicated edges.** A remote copy
  reads each trigger press as a full pull (§7), so during a partial pull the owner and a guest can
  disagree on the moment the view (and the trail) goes up by a few frames — a prism or two at the edges.
- Mass Mode is a toggle replicated by re-running the press on every peer; a press lost to a peer
  would invert that peer's Mass Mode until the next press (the same exposure every edge has).
- The windmill and Mass Mode have **no FMOD events of their own** yet: the trail and shield reuse
  nothing, a steal plays `crushEvent`, an energy blast `smashEvent`.

## In-editor verification

**Own-vessel pass (2026-10-13, §5b; never opened in the editor):**

H1. **Toy Box > Vessel Changer → Thresher**: a faceted shark, not the Squirrel — scythe tail curving up and
    back, dorsal fin, the dorsal / eyes / scythe blade / hitch ring in your domain colour. No Squirrel mesh
    anywhere (Hierarchy: `ThresherHull` with `ThresherPectoralL/R`, `ThresherTailBase`, `ThresherLobe0..2`).
    Console clean (no "has no ThresherHullBuilder" warning).
H2. **Tail (2026-10-19)**: flying straight, hands off or at cruise, the tail does NOT beat — it lies along
    the towed chain. No gap opens between the scythe's segments. Test on a phone too (the 2026-10-19 report
    was a mobile run).
H3. **Stick**: a hard turn banks the hull into it and twists the pectorals; the tail lags out of line,
    sways back past straight when the turn ends, and settles. Lifting the thumb off the screen eases the
    bank flat instead of snapping it.
H4. **Ball**: full LT — while the ball stops the pectorals flare down; planted, the tail swings round toward
    the ball and the hull banks into the orbit, harder as the spin builds. A smash (or a launch) cracks the
    scythe's tip toward the ball. The chain leaves the shackle at the whip's tip along the tail's own line,
    without a kink.
H4b. **Rings (2026-10-19)**: in Thresher Time (and Skim Race, and an arcade card's preview), swing the BALL
    through the lit ring while the hull passes outside it — the ring counts; the hull alone still counts.
H5. **The ball** is a spiked morning star, the spikes legible as it rolls; colours unchanged (§5).
H6. **Elements** (FrogletTools element tools or crystals): Charge raises the dorsal and widens the blade,
    Mass fattens the body, Space lengthens the scythe, Time spreads the pectorals — each eased in.
H7. **Hit box**: ram a rival prism and another vessel head-on and from the side — contacts register as
    before (the hit box is the shark's body, 1.6 × 1.4 × 5.2).
H8. **Crystal hull fusion**: collect each element's crystal — its faces fly onto the SHARK hull (solved on a
    worker at spawn), never onto an invisible Squirrel.
H9. **HUD and Arcade**: the four row icons are the new glyphs (Mass Mode is the ball laying prisms, not a
    weight); the vessel's card in the carousel / Toy Box is the gold shark render.
H10. **Jets**: two plumes stream back from beside the tail base; none points sideways.

Current as of round 5 (2026-10-13). `Docs/UNITY_VERIFICATION_CHECKLIST.md` keeps one entry per round.

**Analog triggers (2026-10-13, a gamepad; never opened in the editor):**

A1. **Partial LT**: tow at cruise, squeeze LT to about half — the ball slows and the ship begins to curve
    round it; the ball never stops. Release: back to towing, no jolt.
A2. **Full LT**: squeeze LT all the way — the ball eases to a stop (no snap) and the ship hooks smoothly onto
    the orbit, continuing the way it was already turning. Slam LT instead: still no single-frame stop.
A3. **RT**: with RT released, a hard turn lets the ball swing out (~30 u); planted, the ship swings wide.
    Squeeze RT: the chain draws in over ~0.5 s and the spin speeds up; the chain's colour does not change
    when a tighten would crack (no READY cue). Slam RT from slack while planted: a fast but not instantaneous haul.
A4. **Camera**: planted with LT full and RT eased off — no launch view. Pull RT full — the camera glides in
    (keeps its turn, then settles; no freeze). Ease RT below ~90% — it glides back out.
A5. **Let go**: ease LT below ~90% — the ship leaves smoothly (the hull eases out of the spin; no snap),
    in the launch view landing on the crosshair's line within a few degrees.
A6. **Keyboard / touch**: Q / Left Shift / the LT button plant as a full pull; RT released means SLACK.
A7. **Other vessels' cameras** are unchanged (`MaxFollowAngularAcceleration` stays 0 for them).
A8. **MPPM**: a guest sees the host's ball stop at the press (expected, §7); scoring agrees.
A9. **Aim from where you pointed** (2026-10-21): fly at a landmark, plant (LT full), pull RT full — the launch
    view's crosshair sits on (or in line with) that landmark, no realigning. Aim away with the sticks, ease RT
    off for a moment and back: the view stays (or, after a longer ease, comes back) on the aim you set.
A10. **Grip sag**: in the launch view, let either trigger sag a little for an instant — the view holds, no
    camera re-ease.
A11. **The shot follows the crosshair** (2026-10-21): in the launch view, ease LT off only to about 3/4 and
    keep RT fully pulled — the ship leaves at the launch point and flies straight down the crosshair's line,
    hauling the ball behind it; it is not swung back round the ball. Repeat with LT snapped off, and with RT
    released: the same line. Then squeeze LT halfway: no brake until LT has come back near rest first.

**On a phone (2026-10-21, §1 "On a phone"; never flown on a phone):**

P1. **Both thumbs off, aimed by tilt.** Toy Box > Vessel Changer → Thresher on a phone (or Unity Remote). Fly
    with two thumbs, lift the RIGHT thumb - the ball stops and you swing round it; no crosshair (the chain is
    slack). Now lift the LEFT thumb too: the spin does NOT end - the chain draws in, the spin speeds up, and within
    about a second the camera glides into the launch view with the white crosshair, aimed at what you were flying
    toward. Hold the phone still: the crosshair holds. Turn the phone like a wheel: the launch point slides round
    the circle; tip it forward and back: the aim and the orbit pitch with it. Put ONE thumb back on the glass: the
    ship leaves from the crosshair's point, boosted (far faster than a plain release), straight down the
    crosshair's line, and the camera glides back behind it. Then: lift the right thumb and put it straight back
    (no second lift) - a plain release on the tangent, no launch view; lift the LEFT thumb alone and then the right
    - tilt flight, nothing planted; tap the Mass Mode card - it toggles and does not plant. A pad and a keyboard fly
    exactly as A1-A11 describe.

1. **Toy Box > Vessel Changer → Thresher.** The hull swaps in with a ball 22 u behind on a chain, in
   front of the camera; the HUD shows the four Thresher icons (Wrecking Ball · Mass Mode · Winch ·
   Plant) and petal bars. Console clean. The ball wears your **lit** colour: it spawns in Mass Mode (§2b).
   **Press A once** to leave it before steps 2-5; step 6 covers Mass Mode itself.
2. **Slow ball**: tow gently into a RIVAL trail — prisms are destroyed, no explosion, the ball is in
   your domain colour. Into your OWN older trail — the ball bounces off, nothing breaks.
3. **Whip**: hold RT ~1 s, turn hard ~1 s, snap back briefly, release. No lime on the chain;
   on release the ball goes red, destroys everything including your own trail, each hit a blast
   (string, not per prism), first hit with a hit-stop, debris along its path, `x2, x3…` counter.
4. **Chain**: let the chain out and swing it slack — it curves smoothly, no kinks; taut it is
   straight. Sweep it, taut OR slack, through rival prisms: sliced (a shielded one loses its shield,
   then dies on the next pass); through your own older trail: shields appear.
5. **Chain energy**: slice a few rival prisms — the ball's rim burns toward white and the SPACE card's gauge
   fills. Tow the slow ball into a rival prism — it explodes, bigger the more you sliced; rim and
   gauge empty. Bounce off your own trail — no blast, nothing spent.
6. **Mass Mode** (A, back on): the ball turns your lit colour. Through a rival trail: prisms flip to your
   domain (no blasts, even red-hot); through your own: shields; it lays a trail of your prisms. Press
   A again, hit a rival prism: one big blast. Swap to another hull and back: the Thresher is in Mass Mode again.
7. **Plant and spin** (LT): from straight flight with the ball behind, the ship swings wide and
   curves onto the orbit (no snap, no stall); RT up winds in and spins faster.
8. **Launch view**: once it spins, the camera glides (~0.9 s, no wobble) to sit level behind a point
   on the circle, looking along the launch path **toward what you were pointing at when you planted**; a white crosshair at screen centre (it never turns lime). Stick X slides the point round the circle; stick Y tilts the whole
   orbit with the camera. Hold RT: the point stays on the ship's own circle. **The hull lays no trail
   while the crosshair is up** — no ring of your prisms round the orbit — and laying resumes the
   moment you launch (or the view drops).
9. **Sight**: a Time-petal (diamond) window top-left shows the path magnified with its own crosshair;
   squeeze LT deeper to zoom (to 6°), ease to a light hold to widen; the main view never zooms.
10. **Launch**: release LT anywhere in the lap — the ship leaves exactly from the point along the
    crosshair; released just before the point, almost no wait. **Every** such launch leaves boosted (×4.8 the
    orbit — far faster than any plain release), whether released just before the point or a lap early; compare
    with a plain release from a slow orbit (no crosshair), which leaves at orbit speed. The camera
    glides back behind the ship (~0.8 s, no swing, no pop). Let a spin decay instead (pay out RT): the
    same glide.
11. **Windmill**: fly through an OMNI crystal — the ball whips red-hot round the ship across your flight
    path for ~12 s; RT changes its radius. An elemental crystal does not.
12. **Enemy vessels**: hit an AI/rival hull with the ball or the chain — they lose petals and you score
    a Strike (once a second per victim); nothing else happens to them.
13. **Upgrades** (FrogletTools element tools or crystals to L5): Charge (Magnet) — the free ball curves
    toward a nearby enemy; Mass (Armoured Trail) — Mass Mode's trail prisms arrive shielded; Space
    (Breaker) — a red ball smashes a super-shielded prism; Time — no upgrade (open slot; the HUD's
    Time card still marks L5). Below 5: more petals per hit, bigger trail prisms, bigger max blast, faster
    spin-up.
14. **Other vessels**: Squirrel, Dolphin, Scarab fly unchanged; the **Serpent's** scope eyepiece looks
    exactly as before (it shares `ScopePipView` / `ScopePetalImage` with the Thresher's sight).
15. **MPPM two clients**: the guest sees the host's ball, chain, windmill and Mass Mode trail; a host
    hit-stop does not freeze the guest; the host's camera never moves the guest's. Expect the guest's
    copy of the ball to look off for up to a lap during an aimed launch (§9).
16. **Ball and chain look**: a dark ball with a bright rim in your domain colour; studs legible when
    white hot; red and blooming when hot. The chain a round iron tube, rim brighter while taut, never
    lime — every colour change a quick blend, never a flicker.

Tuning order if it feels wrong: `maxLen` vs the hull's turn rate (whether the ball swings or falls
slack), then `smashSpeed`, `explosionDiameter`, then `crack` / `reelSpinCap`. Camera: `spectateSpinRate`
(when it detaches), `aimYawRate` / `aimElevationDegrees` (how the aim feels), then `cameraZoomInRate`
(how lazily it comes home), `launchBoost` (the aimed launch's speed). Energy:
`energyDiameterPerUnit` / `energyMaxDiameterScale`. Vessel hits: `vesselHitPetals`, `magnetRange`. Mass Mode:
`massTrailSpacing` (trail density). Windmill: `windmillSeconds`, `windmillSpeed`.

## Follow-ups

### Refactor rows (2026-10-30 snap-aim + exit-buff ship pass, `cece/sweet-newton-78wr4o` — rows only)

- **`ThresherChainSolver.LaunchLeadRadians` has no game caller now (debt CREATED).** Aimed launches leave with no
  lead since 2026-10-30, and `ThresherExecutor.SetLaunchLead` was removed with its one caller, but the solver keeps
  the lead (`TryLaunch`'s chord branch) because `ArmedLaunchWithALead_LeavesAlongTheOrbit_WithoutALead_AlongTheAim`
  pins it and the plant lab still leads its launch. Retire it with the lab's next round, or keep it as the lab's.
  Measure: `grep -rn "LaunchLeadRadians" Assets/_Scripts --include=*.cs | grep -v Tests/` → the solver alone.
- **The plant lab flies a different aimed launch than the game (debt CREATED; incompleteness of a lab, a report).**
  The lab still winds an aimed launch's spin down with a lead, has no snap aim, no stick ease and no exit buff.
  `parity.cjs` passes because it covers the solver, not the transformer or the camera. Port the four when the lab
  next runs a round. Measure: `grep -n "rlSpinDown\|armLaunch(" Docs/Studios/ThresherPlantLab.html`.
- **Remote copies do not know the exit buff (debt CREATED).** A guest's machine steps the host's ball from the hull's
  replicated motion (the `LateUpdate` fallback), which now includes the buff's extra travel, while its own chain
  physics does not carry the rig: the guest's copy of the ball can trail far behind or re-seed beside the hull
  (past 3 chain lengths) during the 8 s. Same shape as the "remote replica never arms" row below. Measure in MPPM:
  host makes an aimed launch, guest watches the host's ball for 8 s.
- **Three `author_*` generators are red on bleeding-edge itself (debt WALKED PAST, not this branch's).** `gates.sh`
  on this branch and on a clean `origin/bleeding-edge` (45871264) worktree fail identically:
  `author_meerkat_assets.py` (`MeerkatWormholeConfig.asset: onCombatHitLanded is not Event_CombatHitStats`),
  `author_undertow_assets.py` (`ScarabCavitationExplosionImpactorDataContainer.asset` line 16 differs) and
  `author_voyage_assets.py` (`Toy_Voyage.asset` drifted). Each needs its owner to say whether the asset or the
  generator is right. Measure: `python3 Tools/Build/author_<name>_assets.py --check`.

### Refactor rows (2026-10-21 launch-view ship pass, `cece/youthful-johnson-hccyzf` — rows only)

- **The launch line's three numbers are solver constants, not dials (debt CREATED).**
  `LaunchLineTrailDegrees` 10, `LaunchLineMaxSeconds` 3 and `LaunchReleaseRestDepth` 0.2 are `const`s in
  `ThresherChainSolver`, because a `ThresherDials` field would also need a lab dial and a row in parity.cjs's
  "20 analog dials" asset check. That is fine while they are bounds, not feel. If anyone tunes one, it becomes a
  dial: add the field to `ThresherDials` and the asset, add it to the lab's `SHIPPED`/`analogDials`, and parity's
  dial count goes to 23. Measure first: `bash Tools/Build/thresher_chain_harness/run.sh` (the `AimedLaunch_*` rows).
- **The lab's own vessel arms with boost 1; the game arms with `launchBoost` 4.8 (debt WALKED PAST).**
  `ThresherPlantLab.html` `armLaunch(..., boost)` takes the boost since 2026-10-21, but the page's vessel
  (`s.armLaunch(this.cam.aim, this.Q.perfectWindowSeconds, 1)`) and its "Perfect Release" window predate the
  2026-10-13 rule that every aimed launch takes the boost, so the page FLIES a different launch than it gates.
  That is incompleteness of a lab (a report), not an inconsistency in the game. Fix when the lab next runs a round:
  `grep -n "perfectWindow\|armLaunch(" Docs/Studios/ThresherPlantLab.html`.
- **A remote replica never arms (debt made VISIBLE).** `LetGo` arms only while `_spectating`, which is
  camera-side and local-pilot-only, so a guest's copy of a host's aimed launch leaves on the tangent at once and
  never flies the line. The plant's pre-existing §7 exposure, now bigger, because the owner's launch is held on its
  line for up to 3 s. Measure in MPPM: host aims, guest watches the host's ball and hull for the first 3 s.

### Refactor rows (2026-10-14 crosshair-trail + launch-boost ship pass, `cece/relaxed-dijkstra-g6ix3x` — rows only)

- **The trail pen is a fifth last-writer of one flag (debt CREATED).** `HoldTrailPen` writes
  `VesselPrismController.SetSpawnerPaused`, a single bool also written by the Cell's spawner pause, the
  painting runner, Arkway, the mode preview and the Fold. Written on edges only, so it never fights per
  frame, but a launch view that ENDS while the cell holds the pen up releases the cell's hold (the Fold has
  the same exposure, and `Cell.cs`'s own note says so). The fix is the `SetTierHold` shape: a per-owner
  hold set (or a counted pen), so no holder can release another's. Measure:
  `grep -rn "SetSpawnerPaused(" Assets/_Scripts --include=*.cs | grep -v "public void" | wc -l` → 11 call
  sites in 6 files.
- **The Plant Lab's `armLaunch` still has the retired timing window (debt CREATED).** The shipped solver is
  `ArmLaunch(aim, boost)`; `Docs/Studios/ThresherPlantLab.html` still carries
  `armLaunch(aim, perfectWindowSeconds, perfectBoost)` and a `res.Perfect`. Parity cannot see it: every
  scenario arms with the default boost 1 (`TraceDriver.cs` calls `ArmLaunch(aim)`), so the gate passes
  whatever the boost does. Port the lab's signature and add an armed-with-boost scenario to
  `scenarios.json`. Measure: `grep -n "armLaunch(aim, perfectWindowSeconds" Docs/Studios/ThresherPlantLab.html`
  → line 374.
- **`UpdateCamera`'s docstring describes the round-1 camera (prose describing a deleted system, walked
  past).** `ThresherExecutor.cs` ~1050: "looks DOWN on the orbit … a line shows the path, and releasing LT
  flies the ship off along it at once". Since round 4 the camera sits ON the trajectory, the line is a
  crosshair, and a release ARMS a launch that waits for its point. Rewrite it against §5a. Measure:
  `grep -n "a line shows the path" ThresherExecutor.cs` → 1 hit.
- **Time L5 is open (INCOMPLETENESS, a report, not debt).** Recorded in §9; a design question, not a
  cleanup — do not fill it from this row.

### Refactor rows (2026-10-13 own-vessel ship pass, `cece/dazzling-hypatia-nmdhle` — rows only)

| # | Kind | Row | Measured |
|---|---|---|---|
| T1 | debt created | `author_thresher_assets.py` imports `author_stoat_assets`'s document-model helpers, whose 11 error strings say "Stoat.prefab drifted" — a Thresher failure names the wrong file. Extract the helpers (split_docs, remove_instance, remove_gameobject_tree, dangling_refs, mb_header) into a shared `prefab_doc_lib.py` with a file-name parameter. | `grep -c "Stoat.prefab drifted" Tools/Build/author_stoat_assets.py` → 11 |
| T2 | debt created | `ThresherHullForm` repeats `StoatHullForm`'s morph-set machinery (`MorphSet`, `BakeMorphSet`, `BlendPart`, `AssertSameTopology`) and flat-shaded primitives (`AddTri`, `AddQuad`, `AddOctahedron`) — the Scarab and Butterfly forms carry a third and fourth copy. One shared `ProceduralHullMorph` would hold them; the per-hull form keeps only its geometry and `ApplyElementExtreme`. | 152 of 587 non-blank lines of `ThresherHullForm.cs` are identical to `StoatHullForm.cs` modulo the class name (line-set comparison, 2026-10-13) |
| T3 | debt walked past | Two Squirrel leftovers remain on `Thresher.prefab`: `DriftAudioController` and `ProximityBoostAudioController`, both `restrictToVesselClass: 1` / `targetVesselClass: 6` (Squirrel), so they disable themselves here; and the two `VesselTail` instances at (±4, 0, −12) authored for the Squirrel. The Stoat's stage 6 removed its pair of audio components; the Thresher's could go the same way, and its tails want sizing against the 55 u camera (`VESSEL_TAIL_AND_JETS.md` §3). | `grep -n "targetVesselClass" Thresher.prefab` → lines 1100, 1192, both 6 |
| T4 | debt walked past | `MiniGameHUD.cs` ~984-993: a `<summary>` block for the goal-stack method sits directly above `EnsureSpectatorBadge`'s own `<summary>`, so the badge method carries two and the goal-stack method none (pre-existing; not in this branch's diff). | `/// </summary>` followed by `/// <summary>` at line 993 |
| T5 | tool | `check_generated_assets.py` reports a guid-keeping rename (`Thresher_HeavyIron.png` → `Thresher_MassMode.png`) as a `[deleted]` reference. Resolve the referenced guid to its CURRENT owner before calling it deleted. | the audit's one finding on this branch (asset-surgery trap, 2026-10-13) |

### Refactor rows (2026-10-13 analog-trigger ship pass, `cece/zealous-johnson-gopp6t` — rows only)

- **Two input models live side by side in the solver (debt CREATED, deliberate).** `analogTriggers` is on
  in the asset and off in the class defaults, so the digital Plant/winch path stays compiled, tested
  (`ThresherChainSolverTests`, 908 lines) and pinned by parity while the analog one ships. Measure:
  `grep -c "Analog" ThresherChainSolver.cs` → 48; `grep -n "\.Analog\b"` over the solver and executor → 17
  branch sites. Blocking question: once A1–A8 pass in the editor, is the digital scheme retired (delete the
  branches, re-point the 56 digital tests at the analog defaults) or kept as an accessibility option?
- **`_payOut` / `_plantHeld` are now fallback depths under analog (debt CREATED).** `PollTriggers` reads
  them only when the input reports no depth, so the edge bindings still drive keyboard, touch and remote
  replicas. Retiring the digital path (row above) leaves them as exactly that, and they should be renamed
  to say it (`_rtPressed`, `_ltPressed`).
- **The launch sight's zoom code is unreachable under analog (debt CREATED).** `zoomDepth = analog ? 0f : …`
  feeds `ThresherCameraFraming.ZoomTarget`, so `sightZoomDeadzone`/`sightZoomResponse` and the zoom half
  of the Time-petal window do nothing in the shipped config (6 sites: `grep -n "SightZoom\|ZoomTarget"`
  over the executor and `ThresherConfigSO.cs`). Blocked on design: §9 analog item (1), the new zoom input.
- **The `Winch` ability label names the retired mechanic (debt MADE VISIBLE).** RT is now rigidity, but
  `Thresher.asset` still labels the Space ability `Winch` (the description is updated). A label change is a
  design call shown on the HUD card; left as is.

### Refactor rows (2026-10-13 ship pass — rows only, nothing here was changed)

- **`TickExit` re-derives the follow camera's pose (debt CREATED).** `ThresherExecutor.TickExit`
  computes `target.position + target.rotation × (GetFollowOffset() × WarpFieldRuntime.ScaleAt(...))`
  to ease toward the pose `CustomCameraController.LateUpdate` will take — a second copy of a
  formula that is private there (`EffectiveOffset`), and already incomplete: it omits
  `FollowHeightScale` and the rear-view flip, and it needed patching mid-merge when the base added
  the warp factor. Fix: a public `CustomCameraController.FollowPoseFor(...)` the camera itself uses,
  and the executor calls. Measure: `grep -n "EffectiveOffset" Assets/_Scripts/Controller/Camera/CustomCameraController.cs`
  → the camera's own uses; `grep -n "GetFollowOffset" ThresherExecutor.cs` → the copy. Note
  `RearViewLawTests` counts `rotation * EffectiveOffset` sites in the camera source.
- **`ThresherHUDView.chainColor` names the energy gauge's empty colour (debt CREATED).** The Space card
  became the energy gauge (`energyGauge`, FormerlySerializedAs `chainOutGauge`) but its empty-state
  colour field kept the name `chainColor`. Rename with `[FormerlySerializedAs("chainColor")]`.
- **`ScopePipView` / `ScopePetalImage` are now shared by two vessels and still read as the Serpent's
  (debt MADE VISIBLE).** `ScopePipView.Label` defaults to `"SerpentScope"`, and both classes' docs
  narrate the Serpent's rounds; a third consumer would want them under a neutral name. Rows only:
  renaming a component class in a prefab is a guid-preserving `git mv` plus a doc sweep (`/refactor`).
- **The checklist carries six Thresher entries across two branches.** Each round added one (rounds 1–5 on `cece/wonderful-hypatia-4b323s`, the analog triggers on `cece/zealous-johnson-gopp6t`); rounds 1–4 are
  marked partly superseded. When the branch is verified in the editor, collapse them into one 🟢 entry.

### Refactor rows (2026-10-10 ship pass — rows only, nothing here was changed)

Each row carries its measurement; none blocks building on this branch.

- **Stale overrides inherited from the Squirrel (debt CREATED by cloning).** `check_generated_assets.py`
  (after `unity_refcompile`) reports **68** findings, all on `Thresher.prefab`, of which 29 are
  modifications on its nested `Skimmer.prefab` instance naming fields `Skimmer` no longer has
  (`NotifyNearbyBlockCount`, `alignWithTrail`, `blockImpactEffects.Array.data[0]`, …). A/B'd on
  2026-10-08 against an untouched Squirrel copy: identical list, so they are the Squirrel's too.
  Fix both hulls together through `PrefabDriftFixer` (never by hand-editing YAML); blocking question:
  is any of those overrides still load-bearing on the Squirrel after its field renames?
- **`lineMaterial` now serves only the skid trail (debt CREATED).** Since the chain got its own
  `chainMaterial` (round 5), `ThresherExecutor.lineMaterial` is the skid trail's material and the
  chain's fallback; the name and tooltip describe its old job. Rename to `skidMaterial` with
  `[FormerlySerializedAs("lineMaterial")]`. Inconsistency → a fix, not a report.
- **Two colour-blend rates for one cue (debt CREATED).** `ThresherConfigSO.colorBlendRate` drives the
  world colours and `ThresherHUDView.colorBlendRate` the HUD gauge; both are 15 and must be tuned
  together (the HUD view also keeps its own `chainColor`). Pass the rate through
  `ThresherHUDController` from the config instead. Measure first: `grep -n colorBlendRate` → exactly
  two serialized definitions today.
- **~~The hook-on is a 91° velocity snap in the SOLVER~~ — RESOLVED 2026-10-13 (round 5).** Garrett asked
  for a smoother entry, which settled the design call: `BeginPivot` keeps the incoming heading and
  `StepPivot` turns it onto the tangent at `hookTurnRate` 300 °/s (≤ 5° per frame at 60 Hz, measured
  6.9° worst including the orbit's own curvature, against 91.4° before), letting the chain stretch so
  the ship swings wide instead of stalling (flying straight away from the ball: ~15 u of stretch), and
  reels the stretch back as a critically damped spring seeded with the swing-out's own radial speed
  (an exponential reel-back stepped the radial speed and turned one frame by 47°).
  `HookOn_TurnsOntoTheOrbitAtTheCappedRate_WithoutStalling` pins it; `IsHookingOn` reports it.
- **`ThresherCameraFraming` lives in `ThresherChainSolver.cs` (minor).** It is there so the
  harness compiles it from its shipped path with no new wiring; 9 call sites, all in the executor.
  Split it into its own file only together with a `run.sh` change.
- **Other hard-attached hulls with hull-driven snaps (debt WALKED PAST, unmeasured).** Every vessel
  camera is `FixedCamera`; any transformer that rotates the hull itself (a facing snap, a tug, a
  dash) whips the camera the same way. Not measured here — the measurement is the vessel rule 43
  scratch driver per transformer that overrides `RotateShip`
  (`grep -ln "override void RotateShip" -r Assets/_Scripts --include=*.cs`: 3 on 2026-10-10 —
  Thresher, SingleStick, Command), and `MaxFollowTurnRate` is the fix.

- **Art and sound**: real ball/chain art and icons; the six FMOD events.
- **Hull**: its own model, skimmer and jets (still the Squirrel's).
- **Virtual (swarm) prisms** are not swept by the ball or chain.
- **AI**: no AI abilities are authored (both triggers are holds).
- **Random spawns**: `VesselSpawner.SpawnShip(Random)` can now hand out the Thresher.
- **Gibbon id clash**: the Gibbon branch claims `VesselClassType = 13` (the Butterfly's); it needs 15.
- **Pre-existing debt walked past (not fixed here)**: `R_VesselElementStatsHandler.cs` declares
  `R_ShipElementStatsHandler` and `SkimmerBoostPrismEffect.cs` declares `SkimmerBoostPrismEffectSO`
  — `check_generated_assets.py` reports both as "script can not be loaded" on every vessel prefab
  and on the Squirrel's live boost asset. The Thresher prefab's remaining audit findings are its
  inherited Squirrel ones (stale nested-prefab overrides, `ShowTopMostFoldoutHeaderGroup` keys).
