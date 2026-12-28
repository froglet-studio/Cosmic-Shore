# Squirrel "Oak Trunk" Tube Ability

A Squirrel vessel ability: **press to place** a long tube of thick **danger prisms** straight out in
front of the vessel — a giant trunk you rocket through the hollow centre while it obstructs everyone
else. No preview; it just places the prisms.

## Controls (drift simplification)

The Squirrel's drift was collapsed from two triggers onto **one analog trigger**, freeing the other
trigger for this ability.

| Input | Gamepad | Touch |
|---|---|---|
| Drift (analog: drift amount = trigger pull) | Left trigger | keep-left-finger (`OnlyLeftStickAction`) |
| Tube (press to place) | Right trigger | keep-right-finger (`OnlyRightStickAction`) |

`VesselTransformer.singleTriggerDrift` puts drift on the left trigger alone. The Squirrel binds one
drift action to it, so the trigger's 0-1 pull is the drift amount directly (see SQUIRREL_DRIFT.md §1).

The ability fires on the trigger **press** (`Begin`); release (`Commit`) does nothing.

## Placement — straight out the front, led by speed

The tube forms ahead of the vessel along its **nose / flight direction** (`Vessel.Transform.forward`),
at an offset that scales with speed so it appears a fixed travel-time ahead:

```
offset = max(forwardOffset, Speed * leadSeconds)
origin = vessel.position + vessel.forward * offset
rotation = vessel.rotation
```

- `leadSeconds` (default 1) — the tube appears ~1 second of travel ahead, so a faster Squirrel gets
  more room to line up.
- `forwardOffset` (default 24) — a **minimum** floor so it never forms on top of the vessel when
  slow/stopped.

The axis is the flight direction, so flying straight carries the vessel through the hollow centre.
There is no preview and no orientation lean — earlier iterations added a puppet-lean that tilted the
axis and made the tube read as exiting the top; that was removed.

## How it composes with the fundamentals

- **Prisms / Mass** — the tube is real conserved mass laid through the pooled prism path. It **blooms
  in** (continuity law), registers with `PrismSpatialIndex`, and is removed only by an active force
  (skim/ability/fauna) — **no TTL, no decay, no idle culler**.
- **Domain** — the wall carries the caster's domain, so it feeds the containing cell's per-domain
  volume (phase / fauna targeting). Deliberate emergence, not a cosmetic overlay.
- **Elementals** — the wall is **danger** prisms: they slam any vessel body that touches them
  (friendly fire included — locked design, danger effects never gate on domain), and a skimmer that
  grazes them gets **10× boost energy** (`SkimmerBoostPrismEffect.dangerEnergyMultiplier`) — the 10×
  bonus is gated behind the vessel's **Time level-5 upgrade ("Live Wire")** (`dangerBonusElement: 4`; it was on Charge until the re-cut); below it danger skims
  pay base energy. **Time** shortens the deploy cooldown (`cooldownMultiplierAtFullTime`, ×0.5 at
  level 10; on Mass from the 2026-09-24 re-cut until 2026-12-11, back on Time by canon
  `finding:tempo-leaks`; read at the replicated level since 2026-12-27, see below), **Mass** adds prisms to each ring (`segmentsMultiplierAtFullMass`, 8 → 12
  at level 10, read at the replicated level because every peer lays the ring) and at **Mass level 5
  ("Twin Rings")** each deploy lays an extra ring (baseline is ONE ring; `upgradeExtraRings`). A level-0
  Space Skimmer reaches the ring from the centre; the vessel body flies clear of it. Tune `radius`
  so that holds for the live skimmer size. Because the prisms come from the **Boost pool** (below)
  their colliders are live the instant they spawn — a skimmer can boost off them immediately, even
  though a vessel flying the centre usually never touches them.

## BoostRingBuilder — one ring primitive for omnicrystal, joust, and the tube

Three features throw a fly-through **ring of 8 boost prisms** around the flight path, and all three
had the same inconsistency: the player's speed could outrun the prisms' colliders (0.6 s spawn window
+ collider scaling up from zero with the bloom), so the intended skim sometimes never registered.
They now share ONE primitive — **`BoostRingBuilder`** (`Controller/Environment/Spawning/`, next to
`PrismTrailBuilder`) — fix ring behaviour there once and all three follow:

| Case | Path |
|---|---|
| Squirrel omnicrystal hit | `SquirrelVesselExplosionByCrystalEffect` → `AOEShieldedRingSpawner` → `AOEBlockSpawner` + `SpawnableRings` (shielded) |
| Joust (overtake) | `VesselExplosionBySkimmerEffect` → `AOEDangerRingSpawner` → same `AOEBlockSpawner` + `SpawnableRings` (danger) |
| Tube ability | `SquirrelTubeActionExecutor` — one `LayRing` per ring along the axis |

The two guarantees that make the skim deterministic:

1. **Full-size collider from frame 0.** Every ring prism comes from the dedicated **Boost pool**
   (`PrismType.Boost` → `PrismFactory.SpawnBoostPrism` → `BoostPrismPool` in `PrismManagers.prefab`;
   `waitTime = 0`, fast bloom via `Prism.SetGrowthRate`). Under the clock-material law the
   transform is FINAL at stamp, so the authored BoxCollider is already a full-size world
   footprint while the GPU blooms the visual — no per-frame collider compensation.
2. **Speed-independent open geometry.** Prisms lie long-side ALONG the ring axis, "up" outward
   radially — the wide-open arrangement the old ring only reached when fast. The old
   `SpawnableRings` tilted each prism toward the ring centre by `speed * 0.3°` (speed arrived as the
   `intensity` argument from `AOEBlockSpawner`), so a slow vessel got a closed spoke-wheel it
   couldn't fly through. The tilt and the speed pass are gone.

Kind handling: **all kinds** (Danger, Shielded, SuperShielded) apply immediately in
`BoostRingBuilder.LayOne` — with transform-at-final from stamp, shield shells are full-size at
frame 0 and no longer need a deferred `onGrown` callback.

Why the Boost pool is separate: `SpawnBoostPrism`'s `waitTime`/`GrowthRate` overrides aren't reset by
the pool's `OnGet`/`OnRelease`, so on a *shared* pool they would leak into the next plain trail block.
(`AOEDangerHemisphereBlocks` — the Rhino skimmer formation, not the joust ring — also draws from the
Boost pool.)

Tube-specific flow: rings are laid a few per frame (`spawnPerFrame / segments` rings each frame) to
avoid a spike, and on teardown (turn end via `OnMiniGameTurnEnd`, or vessel despawn via `OnDisable`)
the tracked prisms are **returned to the pool** — `PrismKinds.Clear` first, then `Prism.ReturnToPool`
(self-unsubscribing, safe on an already-recycled prism). Scene reloads release the whole pool anyway.

## The cooldown is the same on every machine (2026-12-27)

A press is replicated by re-execution, so the owner's machine and every remote copy run the cooldown gate for
themselves. Until 2026-12-27 the cooldown was scaled by the LIVE Time level, and element levels never replicate: a
remote copy sitting at a lower Time level than its owner kept a longer cooldown and refused a ring the owner had laid
(Skim Race starts I2 to I4 at Time 5, so 15 s on the owner against up to 20 s on a copy). The danger prisms then stood
on one machine only. The cooldown now reads `ElementalScaling.ReplicatedMultiplier`, as the prism count already did.
What that costs: whole levels only, and a Time deficit no longer lengthens the cooldown (it reads as rest).

Still open: a press right at the end of the cooldown can arrive at a remote copy a few milliseconds early by network
jitter and be refused there. Closing that needs the owner to send "ring laid" instead of the press, a change to how
this ability replicates. Not run on two machines.

## Cooldown HUD

`SquirrelHUDController` polls `SquirrelTubeActionExecutor.CooldownRemaining01` each frame and
pushes it to the **ability lockup's** standard cooldown veil — the fleet-wide clockwise radial swept
over the Time card (`VesselHUDView.SetAbilityCooldown`). The Squirrel's own bespoke reload animation
(sink-and-rise, breathing pulse, radial fill on the icon itself, slam-home flash) is **retired** with
its tuning fields: one recharge readout for the fleet beats four per hull, and `SquirrelVesselHUDView`
now only guarantees the icon is drawn whole so it can never read as a second meter. The Time slot
itself was freed by **merging the joust and crystal icons into one impact icon** — a single icon now
flashes on either a vessel hit (joust) or a crystal hit.

## Ability icon — a true cross-section of the ring

The Time card's icon **is the thing the ability makes**: the ring seen endwise, cut perpendicular to
the tube axis. It is not a drawing of a ring — it is the exact orthographic cross-section, generated
from the authored asset by `Tools/Build/author_squirrel_boost_ring_icon.py`, which reads `segments`,
`radius` and `prismScale` straight out of `SquirrelTubeAction.asset` and reproduces
`BoostRingBuilder.LayRing`'s own placement maths. So the icon **cannot drift from the ability**: retune
the ring and `--check` fails until the icon is regenerated (CLAUDE.md ▸ *one authored number per
displayed quantity*).

At the shipped `segments: 8`, `radius: 8`, `prismScale: 4` that is eight 4×4 cube faces on a radius-8
circle. Because each prism is posed with its local **+y along the radial** and **+x along the
tangential**, the squares are rotated by their own 45° step — so the ring alternates four
square-reading prisms (N/S/E/W) with four diamond-reading ones (the diagonals). **That alternation is
not styling; it is what the ability actually builds.** The hollow centre is the flyable bore.

Two properties the generator asserts rather than assumes:

- **The prisms must not overlap**, or the ring reads as a solid annulus instead of as *N prisms*.
  Measured gap at the shipped numbers: **0.897 world units** (5.76 px at 148²). This is a real
  constraint on the ability too — at `segments: 12` on the same radius the prisms interpenetrate
  (gap −0.526), which the generator refuses outright.
- **Pure white, alpha-only.** The HUD tints ability icons at runtime, so any colour baked into the
  sprite would fight the domain tint (same rule as the element petals).

The icon's `RectTransform` carries a legacy 90° Z rotation. It is a **no-op** for this figure: a 90°
turn maps prism *i* onto prism *i+2*, whose square orientation is identical, so the cross-section is
exactly invariant under it. Left as-is deliberately — nothing in the row moves.

### The trap: the vessel prefab was overriding this icon

`SquirrelHUDVariant.prefab` was **not** the last word on the Time icon. `Squirrel.prefab`'s nested
HUD instance carried a prefab-instance override —

```
- target: {fileID: 8778855275387912087, guid: <SquirrelHUDVariant>}
  propertyPath: m_Sprite
  objectReference: {guid: <GyroIcon-PLACEHOLDER>}
```

— and **an instance override always beats the prefab asset**, so the variant's sprite had been dead
for as long as that override existed: the HUD drew `GyroIcon-PLACEHOLDER` no matter what the variant
said. It was the *only* `m_Sprite` override on the instance — the other three ability icons resolve
from the variant — which is the tell that it was a stray edit made on the vessel instance rather than
a deliberate per-vessel pattern.

It is **deleted** rather than repointed, so the variant is the single source of truth for all four
icons. General rule, and the reason this cost a round trip: **a HUD prefab asset does not tell you
what a vessel WIRES** (CLAUDE.md ▸ *Shared prefabs are single sources of truth*). When a HUD change
does not show up in play, dump the vessel prefab's `m_Modifications` for the component's fileID
**before** re-checking the HUD — and dump it as raw lines: the entry wraps `target:` across two
lines, so a naive one-line regex silently reports zero overrides.

## Files

| Role | File |
|---|---|
| Ability config (SO) | `R_VesselActions/Data Containers/SquirrelTubeActionSO.cs` |
| Runtime executor | `R_VesselActions/Executors/SquirrelTubeActionExecutor.cs` |
| SO asset | `_SO_Assets/VesselActions/Squirrel/SquirrelTubeAction.asset` |
| Time ability icon (art) | `_Graphics/Design Assests/HUD UI/Squirrel/BoostRingCrossSectionIcon.png` |
| Icon generator (`--check`) | `Tools/Build/author_squirrel_boost_ring_icon.py` |
| HUD view / controller | `UI/View/SquirrelVesselHUDView.cs`, `R_VesselActions/Data Containers/SquirrelHUDController.cs` |
| Drift analog toggle | `VesselTransformer.singleTriggerDrift`, `DriftActionSO.playDriftSfx` |
| Input mapping | `Squirrel.prefab` R_VesselActionHandler (`OnlyLeft/OnlyRight` + gamepad `LeftStick/RightStick` overrides) |
| Shared ring primitive | `BoostRingBuilder` (`Controller/Environment/Spawning/`) |
| Boost prism pool | `PrismFactory.SpawnBoostPrism` (`PrismType.Boost`), `BoostPrismPool` in `PrismManagers.prefab`, `Prism.SetGrowthRate` |
| Omnicrystal + joust rings | `SpawnableRings` + `AOEBlockSpawner` on `AOERingSpawner.prefab` (variants `AOEShieldedRingSpawner`, `AOEDangerRingSpawner`) |

## Tuning (all on the SO)

`danger`, `radius`, `segments`, `rings`, `ringSpacing`, `prismScale`, `leadSeconds`, `forwardOffset`
(min floor), `spawnPerFrame`, `cooldown`, `cooldownMultiplierAtFullTime` (Time → cooldown, ×0.5 at
level 10), `minCooldownMultiplier`, `segmentsMultiplierAtFullMass` (Mass → prisms per ring, ×1.5 at
level 10), `upgradeExtraRings` (Mass-5 Twin Rings). Grow-in speed and
collider timing are pool-level, on
`PrismFactory` (`boostPrismGrowthRate`, default 8 — `PrismScaleManager` clamps
`growthRate * deltaTime` into [0.05, 0.1] lerp/frame, so ≥6 pins the max bloom speed) +
`SpawnBoostPrism` (`waitTime = 0`); the collider never waits on either (full-size from frame 0 —
transform final at stamp under the clock law). **`radius` needs in-editor tuning against the live level-0 skimmer
size.**
