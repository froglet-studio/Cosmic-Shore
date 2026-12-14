# Urchin rework rw-urchin-1xe8jv: the one-thumb sphere (design pass, NOT BUILT)

**Status:** design pass, order 1 of the work order `Docs/LoopAtlas/reworks/rw-urchin-1xe8jv.md`. Proposed and enacted by
Garrett from the atlas Vessel workbench on 2026-12-11 (00:13 UTC). Nothing under this folder's code has changed yet;
the docs it replaces (`URCHIN_CHAIN_SPIKES.md`, `URCHIN_TRACK_PROJECTOR.md`, `URCHIN_TRAIL_RIDER.md`,
`URCHIN_REVERSE_FLIGHT.md`) still describe the shipped Urchin until order 2 lands. Every number below is a first pick
with its reason; a person flies it and signs off fun.

Garrett's why, in short: the Urchin is a sphere, the profile of a hull that does not care about roll, so it becomes a
**one-thumb flyer** with the Brittle Star's face-button mapping, lays **one single-track trail** (the same ribbon its
Make Trail ability lays), and drives forward and reverse on the **triggers**, on a trail and off it.

## 1. Controls (gamepad / keyboard / phone)

The four elements take the Brittle Star's face buttons in the Brittle Star's order (`BRITTLE_STAR.md` 1), so a pilot who
learned one learns both. The triggers stop being abilities and become the throttle.

| Control | Gamepad | Keyboard | Phone (TotemButtons) | Does |
|---|---|---|---|---|
| Time: **Roll** | **A** | Space | Time card | On a trail: let go and phase out (the old Slip). Latching on stays passive, on contact |
| Mass: **Make Trail** | **B** | R | Mass card | Lay a straight stretch of your own trail ahead. 20 s cooldown |
| Space: **Snipe** | **X** | Q / MMB | Space card | Only while attached. Tap: one long spike. Hold and release: a charged long spike |
| Charge: **Burst** | **Y** | F | Charge card | Hold and release: spikes in every direction |
| Forward | **RT** (analog) | W / Right Shift | Fire-style extra button | Throttle forward, flying or riding |
| Reverse | **LT** (analog) | S / Left Shift | Ring-style extra button | Throttle reverse, flying or riding |
| Steer / ride | **left stick** | arrows | the flight thumb | Off a trail: one-thumb steering. On a trail: section 3 |

- Throttle = `RT - LT`, signed, into the same axis `GunVesselTransformer.ReadThrottle()` already feeds (it is the
  reverse-flight axis of `URCHIN_REVERSE_FLIGHT.md`, read from the triggers instead of the dual-stick `XDiff`). Both
  pulled cancel; neither pulled is a stop (the Urchin's `DefaultMinimumSpeed` is already 0).
- Off a trail the hull flies on the fleet's one-thumb model (`SingleStickVesselTransformer`, the Brittle Star's base):
  pitch and yaw from the stick, no roll input. The right stick is unused.
- Phone: the two extra buttons the Brittle Star uses for Fire and Ring become Forward and Reverse (held). A phone has
  no analog depth, so a held button is a full pull.
- Bindings live in the shared list like the Brittle Star's; each map `Input` stays bound so its card is pressable
  (LOCKED 4.ac3).

## 2. The single trail

The Urchin lays **one single-track ribbon** behind it, one prism wide, the same lay `UrchinTrackActionSO` projects
(today's Track Projector). So its own wake is a rail it can ride back along, and Make Trail is the same thing laid ahead
instead of behind. Prism size and spacing are the track's (no new numbers).

## 3. Riding a trail: stick and camera (confirmed by Garrett 2026-12-11)

> **Superseded as the default 2026-12-13** (section 8): after four rounds of the Urchin Controls Lab, Garrett chose rails
> flown the same as flying. The arc below is still built and is `GunVesselTransformer.railControl = Arc`.

- **Stick left/right rolls you around the rail** (around the trail's z axis). The hull orbits the ribbon; the rail
  stays under you.
- **Stick up/down points you along a 180-degree arc**: full up looks along the trail one way, full down the other way,
  centre looks straight out from the rail. Where you point is where Snipe aims.
- **Standing still** (no trigger): the arc turns about the camera's z axis so the camera's up always points away from the
  trail, whichever way you face. The arc's handedness (**chirality**) is the last direction you rolled (left or right).
- **Moving** (a trigger held): the camera's z axis and which way is forward along the rail are **locked**, so rolling
  and pointing never flip your direction mid-run. When you let go of both triggers, forward and back are worked out
  again from where you face, and the camera eases to it over **0.35 s** (the hull's existing camera blend length; long
  enough to read as a turn, short enough not to fight the next pull).
- Ride off the end of a ribbon and you launch at grind speed (kept from Trail Rider).

## 4. The abilities

### Time: Roll (A) - was Slip (B)

Fly into a trail to latch on and ride it; ride off the end to launch at grind speed. Press A on a rail to let go and
phase out for a moment, so you clear the mass you were in without latching back on. Time scales the phase length (0.6
s at rest to 1.6 s at L10, unchanged) and the ride speed (x0.75 to x0.9, unchanged). **Level 5:** unchanged, Slipstream
(enemy trail ridden at friendly speed); the rework names no new Time upgrade.

### Charge: Burst (Y) - was Chain Spikes (RT)

Hold Y and release for a burst in every direction. Each spike steals the prism it hits and sprays new spikes from it,
chaining through enemy territory. The aimed tap shotgun is **retired** (the aimed shot is now Snipe). A tap shorter
than the 0.35 s minimum charge fires the smallest burst.

- **Charge = how many spikes.** Initial burst at full hold: **12 at L0, 36 at L10** (36 is today's gapless golden-spiral
  sphere; 12 keeps a low-level burst readable as a net). A partial hold scales down to 6, as today.
- **Chain decay of 1 per generation:** a spike that hits sprays a child volley of **(V0 - generation)** spikes, with
  V0 = **5 at L0, 8 at L10**. The chain stops at 1 spike or at the depth cap (4), whichever comes first. The existing
  brakes still bound it: territory conversion first, then depth, then `ChainReactionBudget` (6 volleys a frame).
- Charge level also sets spike counts in Snipe's charged shot and the Omni volley (Garrett: "Charge effects the charge,
  space, and omni abilities").
- **Level 5:** when an opposing vessel or fauna is inside spike range (Snipe range, set by Space), the screen edge gains
  a **lime vignette** (lime is the lit/target colour already used for "this will hit").

### Mass: Make Trail (B) - was Space's Track Projector (LT); Trail Rider's passive moves to Time

Lays a straight stretch of your own trail ahead: a rail to ride where the map has none. Your own trail grows as you
pass; an enemy's is stolen. 20 s cooldown (unchanged). Riding no longer refills ammo: nothing on the Urchin spends ammo
after this rework (Burst was already free; Snipe uses a cooldown).

- **Mass = how much your own prisms grow** each pass (0.6 to 1.2, unchanged), and growth now **raises the prism's
  profile aspect ratio** (x and y grow, z does not), so a well-ridden rail gets visibly taller and wider, not longer.
- Track length is no longer a Space knob; it stays at today's L0 length.
- **Level 5:** used while riding, it repairs the **next gap** ahead on that trail. Whenever a gap ahead is repairable it
  previews as ghostly prisms (the existing ghost-prism look) until you use it or pass the gap.

### Space: Snipe (X, hold and release) - new

Only while attached to a trail. The scope comes out as you latch, telling you X is live. Tap X for one long-range spike;
hold and release to charge it, so it sprays a chain of spikes on impact (count from Charge, as Burst's child volley).

- Long spike: **120 u/s for 3 s (360 u)** at L0, twice a Burst spike's 60 u/s so it reads as a shot, not a net.
  Tap cooldown **0.5 s**; charge window 0.35 to 2.5 s (Burst's).
- **The scope lights the prisms it will hit**: a ray along the aim every 0.1 s through `PrismSpatialIndex`, the first
  prism in range drawn lit (its own colour lifted, `Prism.SetColorLift`). No physics, never per-frame.
- **Space = how far each chain spike travels**: the existing range multiplier (1 to 2.5) moves from Charge to Space and
  applies to Burst's chain, Snipe and the Omni volley.
- **Level 5:** an omni crystal hit by a spike turns into **your team's crystal for 10 s** (long enough to fly to it from
  Snipe range at cruise).

### Omni crystal: Energy volley - new

Players hit and prisms stolen by your spikes fill **energy**: +1 per prism stolen, +10 per player hit, 100 to fill.
Energy is spent like a Burst (spikes in every direction), but each spike is a **Snipe shot** (long range), with
counts from Charge and reach from Space. **It fires when the Urchin impacts an omni crystal** (Garrett 2026-12-11): the
crystal pickup is the trigger, no button. The omni card shows the stored energy. With full energy (100) the volley is
the full Charge count; with less it scales down to a floor of 6 spikes; with none the pickup does only what every hull's
pickup does.

## 5. Garrett's answers (2026-12-11)

1. Section 3's rail stick reading is right: up/down points you along the rail through the 180-degree arc.
2. The Energy volley fires on impact with an omni crystal.
3. A quick tap of Y is just the small burst; nothing else.
4. No ammo on the Urchin is intended.

## 6. What it touches (orders 2 to 7)

- Code: `GunVesselTransformer` (throttle source, rail stick, camera lock), the Urchin's input bindings, a new
  `UrchinSnipeActionSO` + executor (or a mode of `UrchinSpikeActionSO`), `UrchinSpikeActionSO` (burst-only, decay
  per generation), `UrchinTrackActionSO` (moves to Mass, gap repair), `TrailFollower` (roll around the rail), the trail
  lay (single track), `Urchin.asset` (labels, inputs), `Urchin.prefab`.
- Players read the names in: the ability map, HUD lockups, control hints, the touch profile row, the Fleet Codex.
- Games that seat the Urchin: Regatta, BroodRush, Skein (its Time game). The Urchin AI rides rails on the old
  dual-stick throttle and must be re-flown (order 6), with its four combo genes re-cued on the Proposed layer.

## 7. As built (2026-12-11, PR 2735)

Every order above is built; none of it has been flown in the Unity editor yet (hand tests: the "Urchin rework" section
of `Docs/UNITY_VERIFICATION_CHECKLIST.md`). Where the build chose something the design left open:

- **Level-5 names** are Claude's, not Garrett's: Lime Sense (Charge), Mend (Mass), Turncoat (Space). Rename them in
  `Assets/Resources/ElementalAbilityMaps/Urchin.asset`.
- **Rail aim** (`GunVesselTransformer.RailAim`): the hull's up holds "away from the rail", left/right turns that round
  the rail, up/down sweeps the nose from along-the-rail one way, through straight out to the side, to the other way.
  The side the centre looks to is the last roll direction (chosen only with no trigger held). Forward is locked while a
  trigger is held; releasing both works it out again from the nose, eased over `railRelatchBlend` 0.35 s, which also
  eases the latch.
- **Single track**: the hull's own lay is one prism wide (`Gap 0`) at the track's size and spacing (3 x 3 x 6, every
  8 u). Approved as Garrett's rework design.
- **Mend** restores the first run of destroyed prisms ahead within 300 u (`UrchinTrackActionSO.mendLookAhead`); the
  ghosts are the destroyed prisms drawn see-through on the local pilot's screen only.
- **Lime Sense** uses a second, lower-priority channel on the vignette (`PostProcessingManager.SetSenseVignette`):
  silence still wins. Range is Snipe's while riding, a Burst spike's off the rail. Rival vessels come from the game's
  player list; creatures from a sphere query, five times a second.
- **Turncoat** needed a new impact row, `ProjectileCrystalEffectSO` (a round touching an omni crystal). Collection
  stays a vessel's; a hold ends when the crystal is collected.
- Reinforced Wake (Mass 5 shields) and Long Haul (Space 5) are retired; `FLEET_MAPS.md` has the new table.

## 8. Three rides, tuned separately (2026-12-13, branch claude/urchin-ride-feel)

Garrett, after round 3 and 4 of the Urchin Controls Lab (`Docs/Studios/UrchinControlsLab.html`, write-up
`Docs/Studios/URCHIN_CONTROLS_LAB.md`, both on `claude/urchin-controls-lab`): "1d, 2d and 3d prismscapes should each
control separately ... rails are fast, surfaces are fun, and volumes are closer to flying but with a feeling like the
quasicrystal or other network is helping guide you subtly." Then: "take this into the game and feel it there."
`GunVesselTransformer`'s **Prismscape rides** header holds every switch; each defaults to the lab's pick and each can
be set back:

| Dimension | Switch (default) | The ride | Back to the shipped ride |
|---|---|---|---|
| 1D rail | `railControl` SameAsFlying | Stick pitches and yaws as in flight. `railCurveCarry` 1 turns the hull with the rail's bends; `railCarveRate` 120 deg/s rolls you round the rail when you steer 0-45 degrees across it (peak 22.5); `railCornerRound` 1 rounds the ride height so the edge has no bump. | `Arc`, `railCornerRound` 0 |
| 2D surface | `surfaceRide` HalfPipe | `PrismscapeHalfPipe`: a blended floor over the scape's prisms, down = the floor you landed on, pump on level ground, air over crests, 180 u/s own / 20 rival. | `Marble` |
| 3D volume | `volumeRide` GuidedFlight | `PrismscapeCurrent`: keep flying; struts, plates and blob bonds within 30 degrees of the course turn you onto them (70 deg/s at full guidance, less while you steer) and lift your speed toward 112 u/s own / 20 rival. Not an attach: `IsRiding` stays false. | `Marble` |
| Flora routing | `routeByPlant` on | `PrismscapeScape.RideDimensionOf`: a plant rides as the majority of its prisms near the contact. | off |

The formulas are in `PrismscapeRideMath` (tests: `PrismscapeRideMathTests`). In the game, touching a prism pays the
payoff (steal, grow, restore), so a flora prism you touched is yours: guided flight through flora runs at the own speed,
where the lab (which never stole) showed 47 u/s. Hand tests: "Urchin rides" in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

**Roll alignment (2026-12-14).** Garrett: "one thumb flying does not give control over the roll axis ... on a prism
scape it has be influenced by the prism-scape such that the up vector is as orthogonal as it can get, by rotating around
the urchin's forward vector, to the attached prism's forward vector ... for 2-d prismscapes we will want this vector to
be parallel to the z vector of the prism. for 3d prism-scapes we can go use the same logic as 1D." The stick stays the
flight stick on every dimension; the scape supplies the roll, always about the hull's own forward, so the aim never moves:

| Dimension | Up is turned toward | Rate (field) |
|---|---|---|
| 1D rail | square to the rail's smoothed axis (trail prisms lie with +Z along the trail) | `railRollAlignRate` 6/s, full once the nose is `railRollAlignFullAt` 20 degrees off the rail |
| 2D surface | the floor normal, the blended prism +Z (`PrismscapeHalfPipe` builds its attitude as `LookRotation(nose, floor normal)`, so this held already) | the half-pipe's `floorSmoothing` |
| 3D volume | square to the line the network guides along, scaled by guidance | `guidedFlight.rollAlignRate` 4/s, `rollAlignFullAt` 20 |

Looking straight along the line there is no roll to make, so none is made. Pitch the nose straight off a rail and the
two square rolls tie; the hull rolls the way it last rolled, so holding the pitch walks you on round the rail (the ride
height follows the up, `RideSurfaceOffset`). Math: `PrismscapeRideMath.RollToClearRadians`.

## 9. The path light (2026-12-14, branch claude/urchin-path-light)

Garrett: "predict a path along the faces of the prisms further ahead in a 1-d prismscape. and light up those prisms ...
you could do this for all 3 dimensions of prismscape", then "light up to 100 or untill moving off an edge" and "some
trajectories should calculate as helical on a 1D prismscape and show a fun contours on a 2d prismscape." Tried first
in the Urchin Controls Lab (round 5), then built in the game:

| Prismscape | The ghost runs | It stops |
|---|---|---|
| **1D rail** (same as flying) | `TrailFollower.StepGhost` (the ride's speed chase and projection, no payoff), the stick's flight turn, the facing hysteresis, `RailAssistStep` (curve carry, roll alignment, carve) and `RideSurfaceOffsetFor` | 100 prisms, or off the end of an open ribbon |
| **2D half-pipe** | `PrismscapeHalfPipe.Step` on a copy (`CopyFrom`) | 100 prisms rolled onto, or over the rim |
| **3D guided flight** | `PrismscapeCurrent.Step` on a copy, flight's turn and roll, at today's speed | 100 prisms' spacing, or out of the volume's reach |

A held stick carves and rolls the rail ghost round the rail, so the lit faces wind round it as a helix; the half-pipe's
swing draws a contour. The ghost steps at `pathLightStep` (1/30 s) for at most `pathLightMaxSeconds` (4 s). The real ride
and the ghost share `RailAssistStep` and `RideSurfaceOffsetFor`, refactored out of `RailAssist` and `RideSurfaceOffset`
with no change to what they compute. Only the local human pilot's path is lit; the light fades in and out
(`pathLightEase`). Knobs on `GunVesselTransformer`, Path light header; `pathLight` off turns it off. The shader side is
its own channel, not a LIT slot (`Docs/LIT.md`, "Path light").

