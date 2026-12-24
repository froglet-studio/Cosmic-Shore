---
name: fauna-motion
description: Make a Cosmic Shore creature MOVE well - fluid, varied, locked to its own form, and cheap. Use for ANY fauna animation or motion work - a new creature's swim, "it looks stiff / robotic / like a model on a stick", "the animation doesn't match its form", "all of them move the same", a stroke or beat that doesn't drive the body, a serpent or dragon that doesn't trace its own path, possessed-fauna attack and boost animations (the Jewel Wasp's triggers), behaviour variance (moods), or the motion's cost (per-frame CPU, GC, MaterialPropertyBlocks, batching). Loads the motion stack (flock, mood, stroke, wave, turn, riders, triggers, path), the ten rules, recipes by form (jet, flap, serpent, fish, rowing), the lab that renders it (Tools/Build/fauna_kit/motion/) and its bars. Pairs with /fauna (the alive contract), /fauna-maker (bodies), /shapeshifter (the kaiju colonies' path).
---

# Fauna motion: every creature moves the way its form says, never the same way twice, for free

Garrett, 2026-12-13: *"all the fauna need some serious animation work aiming for fluid motions, variance in their
behaviors, performant optimization ... developing the skills to be applied to any new fauna."* And on the dragon: *"the
motion and animation must lock up with the geometry so the dragon traces through its own path."*

Read `/fauna` §3-4 first (the four motion tiers, and what silently denies sway). This skill is what goes on top.

## 1. The motion stack (what moves a creature, cheapest first)

| layer | where | cost | what it does |
|---|---|---|---|
| **flock** | `LightFauna` / `Boid` tick | already paid | where it goes (goal, food, avoidance). Not limb motion. |
| **mood** | `FaunaMood` (struct), stepped in `GrownFauna.SwimThisFrame` | a few floats | how it spends its speed: cruise, glide, dart, hover; its own temperament from its seed |
| **stroke** | `FaunaGait.StrokeThrust`, `GrownLimbDriver.ThrustPhase` | one cos | a pulse swimmer surges on its power stroke, read off the wave the shader draws |
| **wave** | `SpindleGrownSway.hlsl` (`S sin t + C cos t` baked per vertex by `unity_port.py`) | zero CPU | every vertex's own stroke, a limb's wave adding to its parent's |
| **gait** | `GrownLimbDriver.AdvanceGait` | MPB writes only while it changes | the mood's / a surge's beat and size on the wave, phase-continuous |
| **turn** | `FaunaTurnField` in `GrownLimbDriver`; `ShapeshifterRagdoll` for a morph skin | one MPB while turning | the body bends through its turn instead of pivoting (section 3.5); stroke asymmetry and bank on top |
| **riders** | `GrownLimbDriver.CarryRiders` | per prism | prisms (colliders) ride the same wave on the CPU |
| **triggers** | `FaunaAttackDriver` (added on demand) | only while playing | attack (wind-up, strike, recoil) and boost (streamline) |
| **path** | `ShapeshifterSerpent` + `ShapeshifterColony.SwimThePath` (PR #2902) | per member | a long body traces the head's own trail |

## 2. The ten rules

1. **Motion follows form.** Pick the locomotion family from the body (section 3) before touching a number. A medusoid
   pulses, a wing flaps, a serpent undulates along its own path, a fish beats its tail. Never put a generic sway on a
   body whose form says something else.
2. **The stroke drives the body.** Thrust comes from the same clock and phase the shader draws the stroke with
   (`GrownFauna` reads `GrownLimbDriver.TryStrokePhase`). Two clocks (`Time.time % period` beside `PrismClock * rate`)
   drift apart and the arms snap shut while the body coasts. Lab bar: LOCK >= 0.65 (share of distance swum on the
   power stroke; 0.5 is no lock).
3. **A long body traces its own path** (the dragon, PR #2902 - its three invariants are LAW here): the S belongs in the
   PATH, never in the stations; no dance wave goes on the spine; a serpent's orbit only widens. Every ring sits on the
   head's trail at its own arc length (`ShapeshifterSerpent.Trace`/`Place`), so the body slides through space like a
   train on a track, and the 3D hierarchy is in the path (circle + swell + S), not in the body.
4. **Nothing snaps.** A beat that changes keeps its phase (`FaunaGait.Retime`); every level eases on a spring
   (`FaunaGait.Spring`, `Ease`). A rate written alone to `_GrownFrequency` jumps the wave by clock x delta - at an hour of
   play that is thousands of radians.
5. **Nothing loops visibly.** Layers of a motion run at golden-ratio frequencies (`FaunaGait.Hierarchical`): 1, phi,
   phi^2 never line up, so a 12 s clip never shows its seam. Amplitude falls with frequency (falloff ~0.5).
6. **Variance, with the ecology's numbers kept.** No two of a kind move alike (temperament: beat x0.92-1.08, sweep
   x0.90-1.10, mood lengths x0.75-1.25, spurts x0.6-1.5), and none moves the same way for long (moods). The speeds are
   divided by the chain's long-run mean, so over minutes it covers what it always did. A purpose (feeding) holds a
   cruise. Bar: mean speed within 0.06 of 1 over 10 minutes for every seed (`gait.py --check`).
7. **An action reads in three beats.** Attack: a wind-up against the target (15%), the strike landing at full speed at
   `FaunaAttackDriver.StrikeAt` (0.35, when the hit scores), a recoil that swings past once and settles to exactly 0.
   Boost: tuck in fast (0.15 s), stroke short and quick (x1.8 beat), let go slow (0.45 s).
8. **Zero GC per frame, CPU only where the GPU can't.** Structs and cached arrays; `Hash01` not `System.Random`; no
   LINQ, no closures, no `GetComponent` per frame. The GPU owns the skin; the CPU owns prisms (colliders) and joints.
   A CPU driver writes `localRotation`, never a prism's `localPosition` (except the riders, which are the wave itself).
9. **Return to the batched state.** A MaterialPropertyBlock takes a renderer off the SRP batcher. Write one only while
   something changes (the turn, a mood's ramp, a surge), and come home exactly: the gait phase-locks back to the authored
   wave (at most a tenth faster or slower) before it writes the authored numbers again. Never leave a per-frame write
   running on a creature at rest.
10. **Show it, measure it.** Render the motion (section 5) and look at it beside the numbers; a still never proves motion.

## 3. Recipes by form

| form | examples | wave (spec `sway`) | gait | possession |
|---|---|---|---|---|
| **medusoid / jet** | Octopus, Umbrel, Nettle, Ammon, Squid | `radial`, one phase, `pow` 1.6-1.7 so tips lag (the curl travels out) | `possession.motion.kind: pulse` -> stroke-locked thrust, glide 0.5-0.6, sharpness 2 | boost folds arms into a dart (squid-shaped) |
| **flapping** | Ray, Manta, Albatross, Bat | wings `dir` up/down, phase lag from leading to trailing edge | moods only (no pulse); the turn's stroke asymmetry rows it round | boost tucks wings back (a stoop) |
| **serpent** | the dragon kaiju, eels, worms | NONE on the spine (rule 3) | path-follow; S and swell in the path | a colony: members, not joints; a rider's triggers ripple head to tail on the members' own bodies |
| **carangiform fish** | Clawfish, QuadFish | `SpindleSway` shear, wavelength one body | Strouhal 0.3: f = 0.3 U / (2 A_tail) (`eigen/motion.py`) | lunge |
| **rowing** | Brittlestar | rig (`DampedTransform`) | leading arm, pairs in mirror half a cycle apart (Astley 2012) | all arms whip |

A NEW grown creature gets all of this for free: `unity_port.py` makes it a `GrownFauna` with a `GrownLimbDriver`, so it
has moods, the gait and the triggers. What it must get right in its spec: the `sway` blocks (rule 1), `sway_hz`, and
for a jet `possession.motion = {"kind": "pulse", ...}` - and its prisms must sit on the stroking limbs, because the
power stroke is read off them (`GrownLimbDriver.FindTheStroke`; a body whose riders don't open and close has no stroke
and swims at the mood's speed alone).

## 3.5 Turning: the body follows its head

Garrett, 2026-12-17: "right now the weakest part of the fauna is their animations". A model that rotates about one point
looks like a toy; a shark turns its head and the body follows. Three answers were compared on a playable page and he
picked by eye: "the learned field balanced is perfect for the fauna and the ragdoll chain is perfect for the
shapeshifters."

| body | what bends it | what you do |
|---|---|---|
| a grown creature (`unity_port.py`) | the learned turn field, `offset = A(turn history) x phi(vertex)`; zero when it swims straight | nothing: the port bakes `phi` into the mesh. `"unity": {"turn_field": "smooth"}` in a spec picks the calmer field, `"off"` none. Re-run the port after any reshape |
| a shapeshifter's skin, a colony member | the ragdoll chain (`ShapeshifterRagdoll`, stiffness 0.5): hand-made, not learned | nothing |
| a serpent | its own path (rule 3) | nothing on the spine |

- **A wobble while turning comes from the STEERING, not the bend.** Four fixes to the network failed; low-passing the
  creature's motion AND heading over 0.2 s fixed it (`LightFaunaDataSO.steeringSmoothingSeconds`: wobble down 44%, slip
  down 29%; the port writes it). Check it is set before touching a field.
- Judge a turn by five numbers: slip (skin sliding sideways), limb drag, edge stretch, head drift, jerk. Following the
  path exactly has the least slip and folds a brittlestar's arms, so less slip alone is not better.
- A single matrix fitted to the network explains 99% of it, and Garrett says it "seems just as good". PR #3026
  (open on 2026-12-21) makes it the default with a switch: read its state before changing this layer.
- The trainers are not in the repository (`fauna_kit/turn_field/` holds the shipped fields and the bake).

## 4. The Jewel Wasp's triggers on any host

RT (attack) calls `Fauna.PlayPossessionAttack(target, seconds)`; LT (boost) calls `Fauna.PlayPossessionBoost(seconds)`
from `JewelWaspExecutor.Burst`. Both default to `FaunaAttackDriver`, added on demand: a body with a rig (a hub of >= 3
joint chains; prisms and crystals are never joints) whips or folds its chains; a body without one (a shapeshifter: its
body spindle carries skin and prisms together) lunges or stretches as one, thinning to keep its bulk; a grown body's
wave also surges (`GrownLimbDriver.SetSurge`). A species with its own move overrides either (`WormFauna`'s lunge).
Presentation only: the executor decides the hit (`StrikeAt`) and the speed.

## 5. The lab: see it before Unity

```bash
cd Tools/Build/fauna_kit/motion
python3 gait.py --check                                   # the C# arithmetic's twin vs golden.json + the speed bar
python3 animate.py octopus --out /tmp/o.gif               # its own swim: moods, stroke-locked surge, the strip below
python3 animate.py octopus --before --out /tmp/b.gif      # the old steady swim, for a before/after
python3 animate.py octopus --triggers --out /tmp/t.gif    # LT boost, then RT attack
python3 animate.py octopus --metrics                      # LOCK, SMOOTH, mean speed, mood variance across seeds
```

The strip under the creature plots the stroke (arms' mean reach) over the speed, coloured by mood: the speed's hump
must sit on the falling edge of the stroke. `gait.py` is `FaunaGait.cs` + `FaunaMood.cs` line for line; change both,
run `gait.py --golden`, and paste the numbers into `Assets/_Scripts/Tests/Editor/FaunaGaitTests.cs`.

## 6. Checklist for a creature's motion

- [ ] Its family chosen from its form (section 3); its spec's `sway` and `possession.motion` say so.
- [ ] `animate.py <key>` rendered and looked at; for a jet, LOCK >= 0.65.
- [ ] `gait.py --check` passes (only if the arithmetic changed).
- [ ] Nothing new runs per frame at rest (rule 9); no allocation in Update/LateUpdate (rule 8).
- [ ] It bends through a turn, and `steeringSmoothingSeconds` is set on its data asset.
- [ ] Attack and boost look right on it (`--triggers`), or it overrides them with its own.
- [ ] A long body: the path carries the S (rule 3; `/shapeshifter`, `ShapeshifterSerpent`).
- [ ] What only Unity can judge is a row in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## 7. Known gaps (the next work, in order)

Closed in round 2 (2026-12-13): a client's copy of the host plays the attack and boost (`JewelWaspExecutor.
ShowHostTriggers`: the host is the creature at the relay's nest, the triggers are read from the recharge jump and the
burst bit, nothing new is sent); a ridden kaiju colony attacks and boosts (`ShapeshifterColony` overrides: strikers and a
head-to-tail ripple on the members' own bodies, never the stations or the path); shapeshifters swim in ONE mood a school
(`ShapeshifterFauna.TickMoods`: a per-body mood would break the school, so the school changes pace together, a large
body less). The pattern for any group swimmer: mood per group, damped by size, a small pace of each body's own.

1. **Moods are motion, not behaviour.** The flock still decides where to go; variance in WHAT a creature does
   (curiosity, flight distance, how long it feeds) belongs in the ecology's tick, under `/ecology`'s locks.
2. **Per-species gait numbers.** Every grown creature shares `FaunaMood`'s table; a spec block (`motion.moods`) written
   by `unity_port.py` would let a jellyfish hover more and a marlin dart more.
3. **A shapeshifter's body has no beat.** Its skin is a morph, not a grown wave, so a school's mood changes its speed
   only; a stroke for the morph body (a breathing scale on the skin, locked to speed) would let a dart look like one.
