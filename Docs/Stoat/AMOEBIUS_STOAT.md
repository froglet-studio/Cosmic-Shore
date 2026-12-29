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

## 10. Frame rate: the renderer's CPU time, 2026-12-19 (night)

Branch `claude/amoebius-frame-rate-e94c47`, cut from this one. Slingshot intensity 2, two Stoats, the AI flying the
player's hull (`autopilot on`), Release, 1600x900, offline, 100 s after the go, RTX 4070 Ti. Two runs before and two
after, from the session report. Nothing drawn was removed or lowered: same prisms, trails, crystals, effects,
resolution and MSAA.

**The 13.3 ms frame of section 7 is the display, not the game.** Amoebius waits for the display's refresh by default
(`RenderQuality.VSync`), and this display runs at 75 Hz (13.3 ms). In these runs more than half of the frames finished
inside one refresh, so the median reads 13.3 ms whatever the frame cost, and what moves is how many frames miss a
refresh. That holds only while most frames make the refresh: on a slower machine or build, once more than half miss it,
the median itself goes up (to 26.7 ms, the next refresh). `--no-vsync` shows the real cost either way.

| | Before (two runs) | After (two runs) |
|---|---|---|
| **Vsync on (as played):** frame p50 | 13.3 / 13.3 ms | 13.3 / 13.3 ms |
| frame p95 | 19.1 / 18.3 ms | 13.5 / 13.5 ms |
| frame p99 | 43.3 / 35.2 ms | 20.3 / 20.8 ms |
| frames over 33 ms in the run | 153 / 101 | 37 / 37 |
| renderer CPU p50 (p95) | 10.6 / 10.7 (16.4 / 16.1) ms | 5.3 / 4.6 (8.3 / 7.4) ms |
| GPU p50 (p95) | 6.6 / 6.4 (11.8 / 9.0) ms | 6.0 / 6.4 (9.5 / 8.2) ms |
| **Vsync off:** frame p50 | 8.2 / 8.8 ms (122 / 114 fps) | 6.7 / 6.6 ms (149 / 152 fps) |
| frame p95 | 14.5 / 15.7 ms | 9.9 / 9.9 ms |
| frame p99 | 28.8 / 31.2 ms | 15.2 / 15.5 ms |
| renderer CPU p50 (p95) | 6.5 / 6.9 (12.4 / 13.3) ms | 5.1 / 5.0 (7.8 / 7.6) ms |
| GPU p50 (p95) | 5.2 / 5.3 (8.5 / 9.1) ms | 4.8 / 4.9 (6.9 / 7.1) ms |
| allocated in the run (vsync on) | 54.6 / 52.0 GB | 14.4 / 14.3 GB |
| GC pause per frame (vsync on) | 1.10 / 1.02 ms | 0.46 / 0.41 ms |

With vsync on, the renderer's CPU figure includes time the driver holds a call until the refresh, which is why it reads
higher than with vsync off. The GPU's transparent pass moves between runs (1.7 to 5.2 ms) with how long a hole's lens is
on screen; the two runs of a pair are the spread.

**Where the renderer's CPU time went** (new in the session report: `cpu.renderSplitAvgMs`, average ms a frame, vsync
off):

| Part | Before | After |
|---|---|---|
| Collect (what to draw) | 2.44 / 2.64 | 1.93 / 1.89 |
| Draw transparents | 1.93 / 1.99 | 1.42 / 1.43 |
| UI | 1.36 / 1.50 | 0.71 / 0.71 |
| Draw opaques | 0.84 / 0.93 | 0.68 / 0.66 |
| Lens scene copy | 0.17 / 0.18 (1.7 to 2.0 with vsync on) | 0.06 / 0.06 |

**The changes kept, each measured on its own with the same run:**

1. **Blend-shape poses.** The Space crystals animate their blend shapes every frame: 20 to 30 meshes, 15,000 to 30,000
   vertices a frame. Each pose copied the base mesh four times, added every shape over every vertex, and rebuilt and
   re-sent the whole vertex buffer, skin weights and indices. Now a pose is written into a kept buffer, a shape adds
   only the vertices it moves, and only positions and normals are re-sent. Collect 2.5 to 1.7 ms, mesh uploads 0.9 to
   0.45 ms. Allocation over the run fell from about 53 GB to 14 GB with all five changes; this one was not split out.
2. **Transparent grouping.** About 4,700 transparent items a frame: an item with the same mesh and material as the one
   before joins its group with no lookup. 0.33 to 0.15 ms.
3. **Transparent sort.** The back-to-front sort moves a key and an index instead of the items. 0.50 to 0.28 ms.
4. **Lens scene copy.** It asked GL which framebuffer and viewport were bound, which makes the driver wait for its whole
   queue. The player now says what it bound. 0.17 to 0.06 ms, and no 1 to 2 ms wait when the GPU is the slower side.
5. **UI.** A graphic's world pose was read with three walks of its parent chain (position, rotation, scale), each
   re-deriving every RectTransform's anchored position. One walk now. 1.2 to 0.7 ms for the same 78 graphics. (A second
   change, writing a graphic's vertices in one block, measured no gain by itself and is kept as it is simpler.)

Tried and not worth more: the sort on a key array carrying the items (0.50 to 0.46 ms), replaced by change 3.

**GPU side.** The sky (0.7 ms), opaques (0.6), transparents (2.7) and post (0.5) were read for work done twice or passes
that could be skipped. None was found that keeps the picture: the scene copy runs only in a frame that draws a lens, the
injected passes cost nothing when none is queued, and the sky is one full-screen draw. The sky's 1.3 to 2.4 ms with
vsync on is 0.7 ms with it off (the GPU clock is wall time). The lens copy is still full resolution where URP's is half.

**Pictures.** Screenshots at 40 s before and after show the same things (HUD, snow, crystals, trails, lens, reticle).
They are not the same frame, since each run is a live race, so no pixel comparison was made. The only place the order of
drawing can differ is two transparent items of one group at exactly the same distance.

**Beside Unity.** No like-for-like Unity figure exists. The nearest record is
`Docs/Reports/SLINGSHOT_PERF_2026-12-04.md`: Slingshot I2 with three AI seats in a batchmode editor, Debug code, capped
at 75 fps, CPU busy 7.8 to 8.3 ms a frame with no GPU drawing, of which 3 to 4.8 ms is the editor's own loop. Amoebius's
whole CPU frame here (game 1.3 ms and renderer 5.0 ms at p50, two Stoats, drawing) is 6.6 ms. Both are held to 75 fps by
vsync on this display, so the difference Yash saw is most likely the frames that missed a refresh (p95 19 ms before,
13.5 ms now), not the median. A Unity Release build was not measured.

**What is left, largest first** (ms a frame, vsync off): the walk over about 5,000 renderers and the poses 0.9, entity
hand-over 0.4 and culling 0.25, instance data 0.5, ribbons 0.3 (rebuilt and re-sent whole each frame), the sort 0.28,
UI 0.7.

To repeat: the run in section 4's last paragraph with `--session-report PATH`, with and without `--no-vsync`, then
`autopilot on` after the go.
