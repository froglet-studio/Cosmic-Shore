# Rhino rework rw-rhino-ubcxqh: the throttle plough (BUILT 2026-12-15, not yet flown)

**Status:** built (orders 1, 2, 3 and 5 of the work order `Docs/LoopAtlas/reworks/rw-rhino-ubcxqh.md`), compiled
against the Unity references in the cloud (player and editor configs, 0 errors in changed files), **not yet flown in
Unity** (`Docs/UNITY_VERIFICATION_CHECKLIST.md`). Proposed and enacted by Garrett from the atlas Vessel workbench on
2026-12-14 (20:40 UTC, live run `rmxnqljzhw6l5`); he answered the design questions the same day (section 9) and asked for
the whole build ("do all the changes", "rework the rhino"). This file is the Rhino's design now; `RHINO_PLOUGH.md` and
`RHINO_RAMP_BOOST.md` are its history. Every number below is a first pick with its reason; a person flies it and signs
off fun.

Garrett's why, in short: the freight-train flight (slow ramp to a very high top speed, inertia, oversteer, the
slide-out fling, ploughing costs no speed) is still true but stops being the Time ability: it becomes **the vessel
itself**. The Rhino becomes a **one-mouse flyer like the Sparrow** with a **set-and-hold throttle** the player can see,
and its Charge and Space level-5s are **two chain reactions tuned to combo and consume a lot**.

## 0. The kit at a glance

| Element | Was | Becomes | Trigger | Scales with the element | Level 5 |
|---|---|---|---|---|---|
| Time | Momentum (passive ramp) | **Rush**: a quick forward burst; while rushing the horn breaks super-shielded mass | A / LMB / one big button | Rush cooldown 4.0 s at rest to 1.5 s at Time 10 | **Invulnerable** |
| Charge | Gore | **Energize Prisms**: ploughed prisms are energized and burst when they stop, a spherical wave that knocks petals off vessels; the horn tip gores rivals | Passive | Wave radius 12 u at rest to 40 u at Charge 10 | **Recharge**: the wave breaks prisms it touches and each becomes its own wave, five generations at most |
| Mass | Heft | **Braker Maker**: while the throttle is coming down the trail's prisms grow | LT / wheel down / lower the throttle bar | Prism growth x1.5 at rest to x3.0 at Mass 10 | **Berm** (name kept): a prism laid while slowing arrives shielded |
| Space | Blade | **Plow**: a cone with its tip on the horn tip | Passive | Cone base radius 7 u at rest to 20 u at Space 10 | **Avalanche** (unchanged): the shove's chain reaction |

The two chain reactions are Charge's Recharge (waves set off waves) and Space's Avalanche (a thrown prism throws the
next). They combo because an Avalanche throw is a plough throw: every prism it moves is energized and bursts where it
stops, so one ram can start a shove chain whose every link starts a wave chain.

## 1. The vessel: freight train, now base (no element)

Kept exactly as `RHINO_RAMP_BOOST.md` § "Inertia and Slingshot (2026-11-19)" ships it, but read by no element:

- Top speed 1400 u/s, climb 110 u/s per second (the Time-rest value, now fixed: Time no longer scales the climb because
  it scales Rush), bleed 90, coast 60, inertial grip and oversteer unchanged.
- **Slingshot becomes base** (it was the Time level 5): out of a slide of 12 degrees or more that settles under 4, the
  hull gains up to 30% of its speed (at most 350 u/s) for a 35 degree slide, never past top speed. Garrett's preserved
  text lists it among the things that stay true, so it is no longer gated.
- Ploughing costs no speed (no `VesselChangeSpeedByPrismEffect`, as today).
- The **Momentum ward** (danger prisms cannot drain the Rhino above half its top speed) is **dropped** (Garrett,
  2026-12-14): Invulnerable is the Rhino's one protection, and it is earned.

## 2. Controls: one mouse, a throttle you can see

The Rhino joins the one-thumb fleet (`SingleStickMouseInputStrategy`, `MouseFlightConfigSO`: Sparrow, Serpent, Grizzly,
Termite, Falcon, Shrike, Scarab). The cone gives it no reason to roll (section 6), so the one-thumb model loses nothing.

| Control | Gamepad | Mouse and keyboard | Phone | Does |
|---|---|---|---|---|
| Steer | left stick | the mouse (one-mouse scheme) | the flight thumb | Pitch and yaw, no roll |
| Throttle up | **RT** (hold) | **wheel up** | drag the throttle bar up | Raise the set throttle |
| Throttle down (Mass) | **LT** (hold) | **wheel down**, or hold **right mouse** / Left Shift | drag the bar down, or hold the Mass card | Lower the set throttle; Braker Maker grows the trail while it falls |
| Rush (Time) | **A** | **left mouse** or Space | one big button (or the Time card) | Section 3 |

- **Set and hold.** The throttle is a value from 0 to 1 that stays where it was set, written to the replicated manual
  channel `InputStatus.Throttle` (owner-write), the one the Scarab's phone slider already writes
  (`TouchThrottleSlider`). The speed target is `throttle x top speed`, reached through the ramp's own climb and bleed,
  so the freight train still takes its time getting there.
- **Rates.** A full trigger pull moves the throttle 0.8 per second (empty to full in 1.25 s: quick enough to react,
  slow enough that a tap is a fine adjustment); a half pull moves it half as fast. One wheel notch is 0.1 (ten notches
  end to end, the same count as element levels). On the bar, a tap or drag sets a new target and the throttle moves to
  it at the same 0.8 per second, so a phone pilot and a pad pilot change speed equally fast.
- **The bar.** A vertical throttle on the right-hand side under the toast container: a marker for the set throttle and
  a fill for the actual speed (so the player sees the freight train catching up). On touch and with a cursor it is
  the input above; on a pad it only shows. Colours from the colour set (LOCKED, `colour_trace.py --check`); its label
  is a serialized field (player-facing text rule).
- **An AI's throttle (2026-12-28).** A seat that is an AI (`IsInitializedAsAI`) flies full throttle until its mode's AI
  writes a throttle above 0 on `InputStatus.Throttle`; from then the hull moves its throttle to that value at the same
  0.8 per second, and writing 0 hands it back. No second speed model: the target is still throttle x top speed through
  the same climb and bleed. A person's hull on autopilot keeps full throttle. The vessel names no mode.
- **Code path.** `SingleStickVesselTransformer.ComputeThrottleTarget` is `ThrottleScaler x boost + MinimumSpeed` with no
  throttle axis in it, so the Rhino gets its own transformer override that reads `InputStatus.Throttle` instead. The
  Rhino's `DefaultMinimumSpeed` is already 0, so throttle 0 is a real stop through `MinimumThrottleBrake`.
- The LT / RT plough steer (`RhinoPloughSteerActionSO`, the shove on press and the steer while held) retires: the
  triggers are the throttle now. Every ploughed prism goes to the side (now: the direction, section 6) it already sat
  in. Garrett built the steer (2026-11-07/09) and is the one retiring it, so no approvals entry is owed.

## 3. Time: Rush, and Invulnerable

- **Rush** (tap): a forward burst of `max(150 u/s, 35% of current speed)` for 0.4 s, eased out like the Grizzly's rush
  (`GRIZZLY_RUSH.md`, cosine ease-out). It goes through the ramp's speed channel, not `ModifyVelocity`: the fleet's
  velocity-modifier channel clamps at 100 u/s, which is nothing to a hull that cruises in the hundreds. 150 u/s is three
  cruises from a standstill (a real jolt at low throttle); 35% at top speed is about 490 u/s, enough to read as a lunge
  at 1400. It may pass top speed for the burst only; the ramp bleeds it back.
- **Cooldown** (the Time scaling, `ElementalFloat`, replicated level): 4.0 s at rest to 1.5 s at Time 10 ("medium
  short"). One charge, no bank: the Rhino is not the Grizzly.
- **While rushing** (the 0.4 s plus a 0.1 s grace for the trailing contact), the horn tip and the cone destroy
  super-shielded prisms instead of ploughing them (section 6). This is the Rhino's one way through a wall.
- **Invulnerable (Time level 5, `IsUpgradeActive(Time)`):** the Rhino cannot lose petals or take any debuff (silence
  included) from any source: danger prisms, vessels, fauna, blasts. Reuse `VesselTimedElementalWard` warding everything,
  exactly what the Stampede already does (`RhinoStampedeByCrystalEffectSO`). Window: the rush plus 1.0 s (Garrett, 2026-12-14), not always on.
- HUD: the Time card's veil counts the cooldown back, as the Grizzly's does.

## 4. Charge: Energize Prisms, and Recharge

- **Energized.** Every prism the plough moves (a shove, an Avalanche throw) is energized. When its slide ends
  (`slideSeconds` 0.25 s, the moment the visual settles) it is destroyed, scored to the Rhino's pilot, and sends out a
  **spherical debuff wave** centred on where it stopped.
- **The wave** (Charge scaling, replicated level): radius 12 u at rest to 40 u at Charge 10. 12 u is about one hull
  length, so at rest a wave only punishes a rival riding the furrow; 40 u covers a lane. It expands over 0.15 s so it
  reads as a ring, not a flash. A rival vessel inside it loses petals as a `CombatHitClass.Debuff` hit (12 points, the
  fleet's area-debuff class), at most once per rival per 1.0 s per Rhino, so a chain is not a shredder on one hull.
  Decided on the Rhino's owner (`ElementalTransfer.IsDecidedHere`), as the gore is.
- **The horn tip gores.** "Hit a rival vessel with your horn tip and its petals come loose": the existing gore
  (`VesselCombatHitByGore`, a Strike, 8 points, once per 1.4 s per rival), moved from the whole hull to the horn tip,
  and with **no ram-speed floor** (`RhinoGoreSpeed` retires: Charge now scales the wave, and a horn is a weapon at any
  speed).
- **Recharge (Charge level 5, `IsUpgradeActive(Charge)`):** a wave breaks every plain or shielded prism it touches, and
  each broken prism sends out its own wave one generation later, **five generations at most** (the first wave is
  generation 1). Each generation waits 0.12 s, so a chain reads as a ripple running across the field. Super-shielded
  prisms stop a wave; only the plough (or a rush) moves them.
- **Budget, so a chain consumes a lot without a frame spike.** At most 32 prisms broken per wave and 160 per chain
  (five full generations), over the prism collision-burst budget the plough already respects (`Docs/PRISM_ANIMATION.md`
  4.12: bursts while the budget allows, the ordinary explosion after). These are caps on a new effect, not fewer prisms
  than the design asks for, so the performance rule does not apply; if play shows chains want more, raise the caps.
- Retires: Carry (`carryDistance`: a thrown prism now bursts instead of flying on), and Gore Steal (Charge L5).

## 5. Mass: Braker Maker, and Berm

- **While the throttle is coming down** (the set throttle is below the actual speed and the hull is slowing), the
  trail's prisms are laid larger: scale `1 + (growth - 1) x slowing`, where `slowing` is the deceleration as a fraction
  of the bleed rate (0 to 1) and `growth` is the Mass scaling, x1.5 at rest to x3.0 at Mass 10. Holding speed or
  speeding up lays the normal trail. "A consolation for losing speed", so the bigger the brake, the bigger the prisms.
- **Berm (Mass level 5, label kept: the change left it blank, and it still means "lands shielded"):** a prism laid while
  slowing arrives shielded. The path exists: `VesselPrismController.turnUpgradeShieldsTrail` already shields prisms laid
  under a condition at a level 5; Braker Maker adds "while slowing" as a second condition beside "while turning".
  This is what turns braking into cultivation at L5: big, shielded walls laid where the Rhino chose to slow down.
- The Mass card stays bound to its input (LOCKED 4.ac3): LT on the pad, wheel down, the bar on touch.
- Retires: Heft (`furrowDistance` stops scaling with Mass; it keeps its rest value, 20 u, so the plough still throws
  clear).

## 6. Space: Plow (a cone on the horn), and Avalanche

- **The cone.** A convex cone with its tip on the horn tip and its base at the fuselage's front: the tip 6 u ahead of the
  old blade's spot (7.5 u forward of the hull), 12 u long, base radius 7 u at rest to 20 u at Space 10 (the old blade's 14
  to 40 u width, halved to a radius; Garrett 2026-12-14: Space scales the radius). The cone stays LOW: its length is an
  `ElementalFloat` authored 12 u at both ends, so it can be given a slope later if play asks. Unity has no cone collider, so it is a runtime-built 8-sided convex `MeshCollider`
  (trigger, `ImpactCollider` routed to the `VesselImpactor`, so `HullColliders` includes it, as the blade did),
  rebuilt only when the replicated Space level changes. `RhinoPloughBlade` becomes `RhinoPloughCone`.
- **The camera has no y-offset**: it looks straight down the horn, so the cone is centred and symmetric on screen and
  the Rhino has no reason to roll (it would roll about a fixed point in view).
- **The horn tip** (a 1.5 u sphere at the tip): a prism it touches is **destroyed**, unless it is super-shielded, which
  is ploughed. While **rushing** it destroys super-shielded prisms too.
- **The rest of the cone ploughs.** A prism it catches is thrown clear of the whole cone, outward from the cone's axis in
  the direction it already sat (the old left/right side choice generalised to a radial direction, so a prism above the
  nose goes up). Clearance, throw by speed (`speed x 0.12 s`, at most 90 u), idempotence, the moving-prism sweep and
  the strike-both-break rule are all kept from `RHINO_PLOUGH.md`. Super-shielded mass is still ploughed (base
  Unstoppable), so linings and tracks can still be pushed out of line.
- **Avalanche (Space level 5, unchanged):** after a strike, the next prism down the line is thrown on, up to 5 links,
  reach 30 u. With Energize every link bursts where it lands (section 0).

## 7. What else changes

- **Omni crystal (Stampede):** unchanged (surge, invulnerable, length earned by ploughing). Its "every gore at the
  Charge 10 ram speed" clause is moot once the gore has no speed floor.
- **Fleet Codex, HUD lockup, control hints, touch profile:** orders 3 and 5, after the build.
- **AI genes riding the old kit:** The windrow (Mass), Straight spool (Time), The landslide (Space), The cruising gore
  (Charge). Order 6 rewrites their cues on the Proposed layer for the AI owner (Yash) to plan.
- **Tests that pin the old kit** (`RhinoPloughTests`, `RhinoReworkTests`, `RhinoLevelFiveKeysTests`,
  `RhinoMomentumCardTests`, `RhinoRampDriveTests`, `RhinoInertiaTests`) are rewritten with order 2, never skipped.

## 8. Build orders (from the work order)

| # | Order | State |
|---|---|---|
| 1 | Design the change into the docs | done (this file) |
| 2 | Build it | done, not flown. `RhinoVesselTransformer` (throttle, Rush burst, Slowing01), `RhinoRushActionSO` + `RhinoRushExecutor` (Rush, Invulnerable), `RhinoThrottleActionSO` (the Mass card's throttle-down hold), `RhinoPloughCone` (Plow, horn tip), `RhinoPloughPrismEffectSO` (radial throw, horn, rush breaks walls, energize on land), `RhinoEnergizeExecutor` + `RhinoEnergizeConfigSO` (wave, Recharge), `RhinoGoreBySkimmerEffectSO` (horn gore, no speed floor), Braker Maker and Berm in `VesselPrismController`, `RhinoHUDController` + `RhinoThrottleBar`, Slingshot base. Retired: the ramp executor on the Rhino, the plough steer, Carry, Heft scaling, Gore Steal, RhinoGoreSpeed, the Momentum ward. Tests: `RhinoReworkTests`, `RhinoThrottleTests`, `RhinoPloughTests`, `RhinoInertiaTests`, `OneThumbVesselCoverageTests` |
| 3 | Rename where players read it | done: `Rhino.asset` labels and descriptions, the phone profile (slider + Rush button), the Bullrush and Landslide cards |
| 4 | Redraw the four icons (`/ability-icon`) | open |
| 5 | Fleet Codex | done in `Docs/FleetCodex/abilities.json`; the published codex page waits for its republish after merge |
| 6 | Retune the AI genes (Proposed layer) | part (2026-12-28, Yash's go-ahead): an AI can set the throttle. It writes the replicated throttle channel (`InputStatus.Throttle`, `RhinoThrottleMath.AISet`) and the hull follows it at the person's throttle rate; an AI that writes none, and the autopilot, still fly full throttle. Bullrush's hunters use it (`BULLRUSH.md`). Still open: the four genes' cues are not rewritten, no AI rushes, and Headlong, Windrow and Landslide AIs still fly flat out (Headlong's shipped AI passed 8 of 40 gates in 300 s at I2 in the headless judge, before and after this change) |
| 7 | `loop_atlas.py done rw-rhino-ubcxqh --status part` | open, a person's step after flying it |

## 9. Garrett's answers (2026-12-14, in the live-run thread)

1. **Invulnerable** lasts for the rush plus 1.0 s; it is not always on ("sounds good").
2. **The Momentum ward is dropped** ("yes drop it").
3. **Space scales the cone's radius** (7 u to 20 u). "The cone height should remain low, but can scale if needed too":
   its length stays 12 u, authored as an `ElementalFloat` with equal ends.
