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

## 3. Riding a trail: stick and camera (my reading; Garrett to confirm)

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
  prism in range drawn lime. No physics, never per-frame.
- **Space = how far each chain spike travels**: the existing range multiplier (1 to 2.5) moves from Charge to Space and
  applies to Burst's chain, Snipe and the Omni volley.
- **Level 5:** an omni crystal hit by a spike turns into **your team's crystal for 10 s** (long enough to fly to it from
  Snipe range at cruise).

### Omni crystal: Energy volley - new

Players hit and prisms stolen by your spikes fill **energy**: +1 per prism stolen, +10 per player hit, 100 to fill.
Full energy is spent like a Burst (spikes in every direction), but each spike is a **Snipe shot** (long range), with
counts from Charge and reach from Space. My pick for the trigger: **the next Burst you release on full energy fires as
the Energy volley** (no new button; the omni card shows the energy). Garrett to confirm.

## 5. Open questions for Garrett

1. Section 3 is my reading of the rail stick and camera; is the 180-degree up/down arc "where you look along the
   rail", or something else?
2. Omni: does full energy fire on the next Burst (my pick), on picking up an omni crystal, or on its own button?
3. The Charge text in the workbench starts mid-sentence ("that releases for a burst"); I read it as "Hold and release
   for a burst". Should a quick tap of Y do anything else?
4. Ammo is gone (section 4 Mass). Keep it that way, or should Snipe spend ammo refilled by riding?

## 6. What it touches (orders 2 to 7)

- Code: `GunVesselTransformer` (throttle source, rail stick, camera lock), the Urchin's input bindings, a new
  `UrchinSnipeActionSO` + executor (or a mode of `UrchinSpikeActionSO`), `UrchinSpikeActionSO` (burst-only, decay
  per generation), `UrchinTrackActionSO` (moves to Mass, gap repair), `TrailFollower` (roll around the rail), the trail
  lay (single track), `Urchin.asset` (labels, inputs), `Urchin.prefab`.
- Players read the names in: the ability map, HUD lockups, control hints, the touch profile row, the Fleet Codex.
- Games that seat the Urchin: Regatta, BroodRush, Skein (its Time game). The Urchin AI rides rails on the old
  dual-stick throttle and must be re-flown (order 6), with its four combo genes re-cued on the Proposed layer.
