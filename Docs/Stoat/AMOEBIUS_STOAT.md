# The Stoat in Amoebius

Checked 2026-12-19 on Windows 11, branch `claude/stoat-in-amoebius-56158a` (cut from `claude/stoat-hole-lensing`).
Amoebius compiles `Assets/_Scripts` as it is, so the Stoat's mechanics are the game's own code. This page says how to
fly it there, what matches the Unity design, what does not yet, and what the hole's physics cost.

## 1. Fly it yourself

1. Unzip `Port/dist/Amoebius-Windows.zip` and run `Amoebius.exe`.
2. On the PLAY page pick the branch `claude/stoat-in-amoebius-56158a` (or `bleeding-edge` once the PR is merged).
3. Press **START GAME** (the offline start, not START ONLINE). The first start builds the game and takes a few minutes.
4. A new profile asks for a pilot name once.

Then one of two ways to the Stoat:

- **Slingshot (a race against one AI Stoat):** Home > **ARCADE** > the **Slingshot** card > pick an intensity >
  **START** > **SKIP** the intro > **GO**.
- **Freestyle (no rules, the menu cell):** Home > **TOY BOX** > **Vessel Changer** > scroll to **Stoat** (fourth row) >
  click it > **SWITCH** (the card then says FLYING) > **BACK** > **BACK** > double-click the cell in the middle of the
  Home screen. The choice is remembered for the next start.

Controls, as in Unity:

| | Gamepad | Keyboard and mouse |
|---|---|---|
| Fly | left stick | W A S D |
| Aim the hole reticle | right stick | mouse |
| Place a hole (tap), or hold for the full turn | RT | left mouse button, or Right Shift |
| Neck Bite latch | LT | |

The launcher was not run in this check: the game was built and started from the same sources with
`dotnet build -c Release Port/src/CosmicShore.Player` and driven through the control port. The menu clicks above are
the ones that were made.

## 2. What matches Unity

Measured in freestyle with a scripted gamepad, against the forecasts in `CONTROLS_PLAN.md` (decisions 14 to 16):

| | Design | Amoebius |
|---|---|---|
| Cruise | 42 u/s | 42.0 |
| Speed with a hole laid | 67 u/s | 67.2 |
| Straight slingshot (sticks at rest, RT tap): turn | 0 degrees | 0.0 |
| Straight slingshot: speed at the hole | 116 u/s | 115 to 116 |
| Straight slingshot: time to the hole | about 0.96 s | about 1.0 s |
| Swing speed | 106 u/s | 106.3 |
| RT tap at full right-stick tilt | about 179 degrees | 177 |
| RT tap at 0.75 tilt | 64 degrees | 62 |
| RT held at full tilt | 180 degrees | 180 |

Also seen working:

- Prisms near a hole are taken up by the gravity field (15 to 618 bodies at a time), collide, and are eaten. The
  gravity field's box pass runs every frame a hole is up (`BlackHole.GravityField.BoxContacts`).
- The hole does not pull the vessel that laid it (`BlackHoleVesselPull` pulled 0 vessels in a two-Stoat race, as
  designed for owned holes).
- The Mass feed gauge (`StoatSlingExecutor.FeedProgress01`) rises as a hole eats prisms that are not its owner's.
- The AI Stoat lays its own holes and finishes the race.
- The HUD: the ability row with its LT and RT marks, and the hole reticle.
- Keyboard A turns the hull; the left mouse button and Right Shift each place a hole.
- No error or exception was logged in any run.

## 3. What does not match yet

- **The hole's look is partial.** The black shadow, its ring and a white hole's core draw. The bend of the scene
  behind the hole does not: the engine has no copy of the scene colour for the shader to read. The hole is easy to
  see and fly around.
- **The neck-latch ring is drawn flat** (`StoatLatchRing` has no translation; it draws as a plain colour).
- **Jobs run on one thread and without Burst.** The gravity field gives the same result, but its cost here is not
  Unity's cost (section 4).
- **Not checked:** aiming the reticle with the mouse (the script can move the pointer but cannot send mouse motion),
  the LT latch on a target, and whether a full feed grants its Mass petal.
- **Log noise only:** `[MouseFlight] ... unknown reason` at start (the Stoat is a two-stick hull, so one-thumb mouse
  flight is not meant to engage), and "Stoat/... has no bake" for the hull fusions (solved at runtime instead).

## 4. What the hole's physics cost

Slingshot, two Stoats (the player's and one AI), Release build, 1600x900, offline. Each row is the median of
30-frame windows in which the number of live holes did not change. Milliseconds per frame, from the game's own
`BlackHole.*` profiler markers.

| Intensity | Live holes | Windows | Prisms in the field (median, range) | `BlackHole.Tick` | of which `Field` | Allocated per frame |
|---|---|---|---|---|---|---|
| I1 | 0 | 14 | 97 (29 to 268) | 0.47 ms | 0.47 | 37 KB |
| I1 | 1 | 79 | 136 (15 to 351) | 0.71 ms | 0.69 | 46 KB |
| I1 | 2 | 12 | 189 (90 to 272) | 0.64 ms | 0.61 | 47 KB |
| I1 | crowded (top quarter by prisms) | 22 | 292 (232 to 351) | 0.81 ms | 0.78 | 59 KB |
| I4 | 0 | 22 | 38 (5 to 172) | 0.27 ms | 0.26 | 15 KB |
| I4 | 1 | 36 | 143 (6 to 266) | 0.82 ms | 0.79 | 54 KB |
| I4 | 2 | 49 | 268 (72 to 618) | 0.87 ms | 0.85 | 59 KB |
| I4 | crowded (top quarter by prisms) | 21 | 370 (294 to 618) | 1.01 ms | 0.99 | 73 KB |

- The worst single window was 1.96 ms (I4, one hole, 190 prisms).
- The whole frame took about 12.7 ms in every row, so the holes did not move the frame time.
- The cost follows the number of prisms in the field, not the number of holes. "0 holes" still costs something
  because prisms a hole has thrown stay in the field until they settle.
- `BlackHole.VesselPull` was 0.004 ms and the hole's drawing (`BlackHole.LensLite`) 0.015 ms.
- **These are Amoebius numbers.** Here every job runs on the main thread as plain C#. In Unity the same jobs are
  Burst-compiled and spread over worker threads, so Unity's cost has to be measured in Unity. What carries over is
  the shape: cost grows with the prisms a hole holds.

To repeat: start the Release player with `--control-port PORT`, send `do arcade Slingshot`, `do arcade intensity N`,
`do arcade start`, skip the intro, `do arcade ready`; then loop `do markers reset`, `wait 30`, `do markers 400`, and
read `BlackHole.*` beside `do eval BlackHoleRegistry.Count` and `do eval BlackHoleGravityField.BodyCount`
(`Port/docs/ARCHITECTURE.md` section 11.4 lists the verbs).

## 5. Engine fixes made for this (all under `Port/`)

- **The Toy Box's top row of cards could not be clicked** (Vessel Changer among them): a Home-screen button in
  another nested canvas took the click. Hit depth is now counted across the whole root canvas, as Unity does.
- **The hole was invisible** (`BlackHoleLensLite` had no translation). It now has a hand translation without the bend.
- **Scripted input:** new verbs `stick left|right X,Y N` and `padhold BUTTON N [V]`, and a scripted stick or trigger
  is no longer overwritten by a real gamepad at rest.

## 6. Follow-ups, not done here

- Draw the bend in Amoebius (needs a scene-colour copy; the branch `claude/project-thread-nxvprn` adds the game's
  full-screen passes and may be the place for it).
- `StoatSwingReticle.Tick` allocates about 700 KB per frame in Amoebius.
- Translate `StoatLatchRing`.
- A mouse-motion verb for the input script, to check mouse aiming.
