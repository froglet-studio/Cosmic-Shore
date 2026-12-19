# The Stoat in Amoebius

Checked 2026-12-19 on Windows 11, on the test branch `claude/stoat-in-amoebius-56158a`, with `bleeding-edge` merged
in. The Stoat's four changes are on `bleeding-edge` now (the hole's look #2911, its accretion disk #2972, the neck bite
aimed along the reticle #2965, the Mass rebalance #2966). **Where the engine side is:** the lens, the reticle, the idle
autopilot and the fix that lets `bleeding-edge` compile in Amoebius are in #2977 (branch `claude/stoat-amoebius-lens`)
and in #2981 (this test branch, which adds the idle hand-over's course arming and a rebuilt launcher zip). Both carry
#2920's injected render passes. Only one of the two is meant to merge. Section 9 is the latest check.
Amoebius compiles `Assets/_Scripts` as it is, so the Stoat's mechanics are the game's own code. This page says how to
fly it there, what matches the Unity design, what does not yet, and what the hole's physics cost.

## 1. Fly it yourself

1. Unzip `Port/dist/Amoebius-Windows.zip` and run `Amoebius.exe`.
2. On the PLAY page pick the branch. Once the engine PR has merged (#2977 or #2981), that is `bleeding-edge`. Until
   then pick `claude/stoat-amoebius-lens` or `claude/stoat-in-amoebius-56158a`: a branch only shows a change once that
   change is on it, and before the engine PR `bleeding-edge` neither draws the lens nor the placement reticle.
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

The launcher path was run on 2026-12-19 (section 9): the zip's `Amoebius.exe`, START GAME, then both ways to the
Stoat. The menu clicks above are the ones that were made.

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
- Before the Mass rebalance was merged in, the feed gauge (`StoatSlingExecutor.FeedProgress01`) rose as a hole ate
  prisms that were not its owner's.
- The AI Stoat lays its own holes and finishes the race.
- The HUD: the ability row with its LT and RT marks.
- The hole placement reticle: the wireframe horizon at the aim point, the curved path and its arrow (after the
  fix in section 5).
- The Mass rebalance (#2966) as merged: the feed is off (`prismsPerFeedLevel` 0), and the stone sizes are the asset's
  numbers (1.0 at Mass 0, 0.1 a Mass level, 0.5 to 2.5). No stone was laid in a check run, so a stone's size on screen
  was not looked at.
- Keyboard A turns the hull; the left mouse button and Right Shift each place a hole.
- No error or exception was logged in any run.

## 3. What does not match yet

- **The hole's lens** draws in full since section 7 (bend, shadow, ring, core), from a full-resolution scene copy where
  URP's is half resolution.
- **The accretion disk** (#2972: swallowed prisms wind round the hole and stretch) has its shader translation on
  `bleeding-edge`, but no check run caught a hole swallowing prisms in view, so it has not been seen in Amoebius.
- **The neck-latch ring is drawn flat** (`StoatLatchRing` has no translation; it draws as a plain colour).
- **Jobs run on one thread and without Burst.** The gravity field gives the same result, but its cost here is not
  Unity's cost (section 4).
- **The reticle is drawn before the lenses**, with the next frame's scene, not after them as in Unity, and its
  facets are shaded by a fixed light, not the scene's.
- **Not checked:** aiming the reticle with the mouse (the script can move the pointer but cannot send mouse motion),
  the LT latch on a target, and a stone's size on screen.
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

- **`bleeding-edge` did not compile in Amoebius** (29 errors): the fauna network stream calls Netcode buffer members
  the engine lacked. They are added. Until that fix is on a branch, Amoebius cannot build that branch's new code.
- **The hole placement reticle did not draw.** It is a mesh drawn by a script render pass. The engine now draws a
  pass's mesh, and the reticle's shader has a hand translation. This builds on #2920.

- **The Toy Box's top row of cards could not be clicked** (Vessel Changer among them): a Home-screen button in
  another nested canvas took the click. Hit depth is now counted across the whole root canvas, as Unity does.
- **The hole was invisible** (`BlackHoleLensLite` had no translation). It now has a hand translation without the bend.
- **Scripted input:** new verbs `stick left|right X,Y N` and `padhold BUTTON N [V]`, and a scripted stick or trigger
  is no longer overwritten by a real gamepad at rest.

## 6. Follow-ups, not done here

- The click order, the input verbs and the Netcode members merged with #2969. The lens, the reticle, the scene copy
  and the AI hand-over are in this branch's PR.
- `StoatSwingReticle.Tick` allocates about 700 KB per frame in Amoebius.
- Translate `StoatLatchRing`.
- A mouse-motion verb for the input script, to check mouse aiming.

## 7. Update, 2026-12-19 (later the same day)

- **The hole was close to invisible.** The engine gave a mesh shader no copy of the scene, so the lens's bend (most of
  what a hole shows against empty space) was left out, and only a small tinted shadow and a faint ring drew. The
  renderer now takes URP's opaque copy and depth copy (`_CameraOpaqueTexture`, `_CameraDepthTexture`) before the
  transparents, in a frame that draws a shader that reads them, and the lite lens translation is the whole shader: the
  bend, the shadow, the ring, the white core, the near fade and the depth rules. Seen in Slingshot: the scene warps
  round both holes. Differences left: the copy is full resolution (URP's is half). The stretched and thinning prisms
  (`PrismGravityWarp.hlsl`) were not looked at.
- **The AI flies the Stoat.** In Slingshot the AI seat laps the course at 120 to 139 u/s, laying a hole and
  slingshotting each cycle. The input script's new verb `autopilot on|off` hands your own vessel to the game's AI pilot
  (`VesselController.ToggleAIPilot`); with it on, the player's Stoat flew at about 148 u/s and kept laying holes. It is a
  control-port verb; the launcher has no button for it.
- **Where the frame goes** (Slingshot I2, Release, 1600x900, one 100 s run, session report): frame p50 13.3 ms, p95
  16.4 ms. CPU: game code 1.6 ms (p50), the renderer's own CPU work 6.6 ms (p50), 13.3 ms at p95. GPU 6.6 ms (p50):
  sky 2.4, transparents 2.7, opaques 0.6, post 0.6. So the renderer's CPU side is the largest part, not the game's
  code and not the hole. No Unity figure was measured beside it.

## 8. The AI flies your vessel when you let go

In a game started from the launcher, leave the controls alone for 5 seconds and the game's own AI pilot flies your
vessel. Any input (a key, a mouse button or move, a pad button, stick or trigger) gives it back at once. There is no key
for it. It only acts on a vessel that is flying (not before the go, not while paused) and never touches the menu's own
autopilot. Code: `Port/src/CosmicShore.Player/IdleAutopilot.cs`.

It is off in a scripted run (`--frames`), on phones, and in a run with a control port, so tools and replays fly what they
are told. `AMOEBIUS_IDLE_AUTOPILOT=SECONDS` turns it on there, and `AMOEBIUS_IDLE_AUTOPILOT=0` turns it off everywhere.
Checked through the control port only (scripted stick input); real keyboard, mouse and pad input were not pressed by hand.

## 9. Check after merging `bleeding-edge`, 2026-12-19 (evening)

**The launcher path.** The zip in the repository held a launcher from 13 October that closed itself at START GAME
(`Process.HasExited` on a process not started yet; fixed in the source since). The zip is rebuilt from this branch.
With the rebuilt `Amoebius.exe`, in its own data folder with a workspace it cloned itself: START GAME fetched the
branch, built the game with 0 errors and started it. In that game:

- **TOY BOX > Vessel Changer > Stoat > SWITCH** gave a flying Stoat in the menu cell (cruise 42 u/s).
- **ARCADE > Slingshot** (intensity 2) loaded and raced.
- Session report for the run (238 s, both of the above): 0 errors, 0 exceptions, no crash. Frame time p50 13.6 ms,
  p95 26.8 ms (the load into the race is in it); renderer CPU p50 8.3 ms; GPU p50 6.6 ms. The 13.3 ms floor is the
  display's 75 Hz refresh (vsync is on), so it is a cap, not the cost.
- One START failed once with `git fetch ... cannot lock ref`; pressing it again worked.

**Seen in a Slingshot run built from the sources:** the lens bends the scene round each hole; where two lenses overlap
each pixel is drawn once (#2972's rule, brought into the translation). One run logged a save error ("Save
'REPLAY_INDEX' failed ... object cycle", shown as a toast on the end screen) and one a fauna exception
(`Spindle.MorphIntoShard`, index out of range). Neither is the Stoat's; both are follow-ups.

**What is not faithful to Unity:**

- The lens reads a full-resolution scene copy (URP's is half).
- The reticle is drawn before the lenses with a fixed light (section 3).
- The neck-latch ring is drawn flat.
- Jobs run on one thread without Burst, so costs are not Unity's.
- The accretion disk and the new latch aim were not seen in a run (the latch needs a target under the reticle).

**The AI hand-over (section 8) flies badly in a race, and that is not fixed.** Yash, 2026-12-19: the AI flying his
Stoat got 3 rings while the AI seat finished, circling near one ring. Cause found: the hand-over started the autopilot
without the race's own steering. It now follows the game's own hand-over (`PilotControl.TrySetAIFlies`, which only a
development build compiles): the mode arms the pilot's course (`IAIPilotArming`), the pilot's input is paused, then the
autopilot starts. The race confirms it ("SlingshotController gave Stoat(Clone) its course") and the hull then flies
the circuit at the AI seat's speed (120 to 150 u/s). But it still threads far fewer rings: 0 to 3 against the seat's 12
to 15 in four runs, passing near a ring and coming round again. The difference between a handed-over hull and an AI
seat was not found, and whether Unity's own hand-over (the Third Eye's "AI flies") does the same was not checked.
