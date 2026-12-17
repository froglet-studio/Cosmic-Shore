# Urchin controls lab

**Live page:** https://claude.ai/artifact/N1hBK9ahHdG2nVGPZLYGtX (private to Garrett until shared) ·
**Source:** `Docs/Studios/UrchinControlsLab.html` (the repo copy is the source; republish to the same URL) ·
**Kind:** browser studio (three.js r128) + headless scorecard + shared decision log (`decisions`).

**The decision it exists to make:** how the reworked Urchin (`rw-urchin-1xe8jv`, built in PR 2735, never flown before
it reached bleeding-edge) should aim and orbit on a rail. Garrett flew bleeding-edge on 2026-12-11/12 and reported the
controls "did not work well". The lab ports the shipped rail model line for line and sets four alternatives beside it.

## Round 7 (2026-12-17, branch `claude/urchin-controls-lab`)

Garrett on round 6: "the 2d surfaces seem to pull me around. even with the spin limit or momentum the look drive was
not accessible or intuitive. grind plus wind was the best among these." And: "we want each surface to be accessible,
intuitive inviting, both at speed as you use them to get around and as a sniper platform where you sight in and use a
throttle to close in on the shot."

**The rule for every new option:** the prismscape never moves your aim. It carries you, rolls you about your own nose so
it sits level, and holds you on it; the stick pitches and yaws your aim exactly as in flight; the trigger takes you the
way you aim, so feathering it closes on the shot.

**Options** (Controls tab cards; opens on Rail A, Surface A, Volume A):

| Scape | Option | What it does |
|---|---|---|
| Rail | Grind + wind (round 6, reference) | full grind along; the look winds you round, and your aim winds with you |
| Rail | A. Grind + wind, steady aim (`railDrive` 5) | full grind along; sight off the rail and the wind rolls you round to face your aim, then stops; hold the stick sideways to corkscrew |
| Rail | B. Face to face (`railDrive` 6) | full grind along; sight 25 deg off the rail and you roll edge over edge to the face your aim points out of (0.22 s a face), even standing still |
| Surface | Half-pipe marble (rounds 3-6, reference) | gravity toward the floor you landed on; your heading eases onto your roll |
| Surface | A. Glide (`surfDrive` 1) | aim held; the floor rolls you level and holds ride height; RT takes you where you aim; let go and you stop |
| Surface | B. Pump (`surfDrive` 2) | Glide with gravity along your line only; let go and you coast |
| Surface | C. Soft marble (`surfDrive` 3) | the marble with a third of the pull and no tug on your heading |
| Volume | Guided flight (round 3, reference) | the network turns your nose onto its line |
| Volume | A. Guided path, steady aim (`volAim` 1) | the network bends your path onto its line; your aim stays yours |

Plus a camera proposal, **Steady horizon** (`camRoll`): the camera's up eases after the hull's instead of being bolted on.
Two new drills: **Space: snipe from a surface** (the gyroid) and **Space: snipe from a volume** (the quasicrystal).

**Platform test** (Platforms tab; `__lab.platformTest()`): each option with the stick held still, at full trigger and
sniping (a crystal 250 u off, a third of the trigger).

| Rail | Speed | Sniper aim drift | Shot clear after | Corkscrew (stick 40%) |
|---|---|---|---|---|
| Grind + wind | 225 | 109 deg/s | 0.87 s (67% of the time) | 0.61 turns/s, view 115 deg/s |
| A | 225 | 0 | 0.37 s (88%) | 0.21 turns/s, view 71 deg/s |
| B | 225 | 0 | 0.07 s (98%) | 0.12 turns/s, view 34 deg/s |
| Along the rail (game) | 225 | 0 | never | 0.24 turns/s, view 87 deg/s |

| Surface | Speed | Aim drift | Slip | View spin | Parked on a wall | Sniper aim drift | Closed in 2 s |
|---|---|---|---|---|---|---|---|
| Marble | 131 | 16.6 deg/s | 8.8 deg | 30 deg/s | 62 u | 71 deg/s | -46 u (away) |
| A Glide | 163 | 0 | 0 | 43 deg/s | 0.4 u | 0 | 85 u |
| B Pump | 159 | 0 | 0 | 43 deg/s | 0.4 u | 0 | 137 u |
| C Soft | 128 | 10.7 deg/s | 8.7 deg | 31 deg/s | 57 u | 40 deg/s | 28 u |

Volumes: steady aim keeps guidance at 72% (the same as round 3) with aim drift 0 and no view roll (round 3: 5.9 and 5.8
deg/s). Steady horizon at 3/s: Glide's view roll 43 -> 37 deg/s, the marble's 30 -> 20, rail B's corkscrew 34 -> 16.

**Prediction:** the predicted and ridden paths are 0.000 u apart at the ride's step for every round 7 option. At the
game's 1/30 ghost: rail A 0.14 u (97% same faces), B 0.40 u (100%). The path check gives 0 u for every surface and
volume option.

**Known limits:** Glide and Pump's view rolls more than the marble's at speed, because holding your aim across the
pipe carries you up the wall (the floor turns under you); Steady horizon trims it. Sniping on a curved surface, your
fixed aim can dip below the floor as it curves away (Glide's shot was clear 58% of the run). Not flown on a gamepad.

**Decisions for Garrett:** which rail (A or B), surface (Glide or Pump) and volume option; whether Steady horizon is
wanted (it would be a change to the game's camera).

## Round 6 (2026-12-15, branch `claude/urchin-controls-lab`)

Garrett: keep "same as flying", but try versions where RT/LT drive you the way the Urchin LOOKS, not along the
prisms' z: the stick alone never rolls you round the trail; you move forward or back and where you look sets the
pitch of the helix round a 1D prismscape. The lit faces show that helix, and the predicted path is measured against
the ridden path with a fixed input.

**Versions** (Controls tab cards; `railDrive` 0-4; tuning on the Look drive tab):

| # | Version | How the trigger moves you on a rail |
|---|---|---|
| 0 | Along the rail (round 5, the game today) | along the rail; the stick carves and the roll alignment rolls you |
| 1 | Look drive | along your nose projected onto the rail's surface, at full ride speed |
| 2 | Look drive, spin limit | as 1, but winding is capped at `driveSpin` (1.5 turns/s); a steeper look slows you instead |
| 3 | Grind + wind | along the rail at full speed; the look adds a wind round it of up to `driveWind` (40 u/s) |
| 4 | Look drive with momentum | as 2, but the motion round the rail chases the target at `driveInertia` (4/s) |

The hull rolls so its up stays the rail's radial (`driveUpRate`), so the look across the rail is a yaw, as in flight.

**Helix on the straight rail at full speed (225 u/s target):**

| Version | 20 deg look | 60 deg look | stick held right |
|---|---|---|---|
| 1 | 4.1 turns/s, 225 u/s | 10.3 turns/s | 14 deg, 2.8 turns/s |
| 2 | 1.5 turns/s, 83 u/s | 1.5 turns/s, 33 u/s | 14 deg, 1.3 turns/s, 139 u/s |
| 3 | 3-7 deg, 0.5-1.5 turns/s, about 225 u/s | | |
| 4 | like 2 | | 10 deg, 1.1 turns/s, 161 u/s |

**Prediction vs ride (Prediction tab; `__lab.predictionTest()`):** 5 fixed inputs (RT looking 20 and 60 deg across,
RT with the stick held right, RT with the stick held up, LT looking 30 deg across) on a straight rail, an arc and the
helix rail, 1.5 s each. Worst gap between the predicted and ridden path, and the worst agreement of lit faces:

| Version | ride's step | uneven frames | game's 1/30 ghost | faces (ride's step) | faces (1/30 ghost) |
|---|---|---|---|---|---|
| 0 | 0.000 | 0.119 | 0.469 | 1.00 | 0.97 |
| 1 | 0.000 | 0.930 | 1.778 | 1.00 | 0.79 |
| 2 | 0.000 | 0.309 | 1.778 | 1.00 | 0.79 |
| 3 | 0.000 | 0.158 | 0.207 | 1.00 | 0.97 |
| 4 | 0.000 | 0.474 | 2.591 | 1.00 | 0.80 |

"Test my input" (Prediction tab) arms a live test: ride a rail, squeeze a trigger past half, and your input is frozen
for 1.5 s; the predicted path (amber) and the ridden one (white) are drawn and the gap reported.

**For the game:** the game's ghost (`GunVesselTransformer.PathLight`, PR 2926) steps at 1/30 s. That is fine along
the rail (0.47 u) but costs up to 2.6 u and 20% of lit faces with a look drive, so a look drive needs the ghost at
1/60 or with substeps. The lab cannot run Unity: once a version is picked, the in-game check is an edit/play-mode test
that rides the same fixed inputs in `GunVesselTransformer` and compares against `TickPathLight`'s points.

**Decisions for Garrett:** which version (or none); the spin cap and wind values; whether the game's ghost moves to
1/60 when the look drive goes in.

## Round 5 (2026-12-14, branch `claude/urchin-controls-lab`)

Garrett, after PR 2925 put the roll alignment in the game: "if this is working well you should be able to predict a
path along the faces of the prisms further ahead in a 1-d prismscape. and light up those prisms. then as players control
the urchin they will see different faces go lit and unlit based on the current trajectory along the prismscape. you
could do this for all 3 dimensions of prismscape."

**What changed in the lab**
- **Roll alignment, as the game has it since PR 2925.** `rollToClear` is `PrismscapeRideMath.RollToClearRadians` line for
  line. On a rail it runs after the stick and before the carve (`rollAlign` 6/s, full at `rollAlignFull` 20 deg); in a
  volume against the guided line, x guidance (`volRollAlign` 4/s). The half-pipe already kept up on the floor normal.
- **The path light (proposal, not in the game).** `pathAhead` copies the hull and runs the ride's own step (rail,
  half-pipe, guided flight, or flight into a latch) at 60 Hz with the stick and triggers held as they are, for
  `litSecs` 1.2 s or `litDist` 180 u, one point every 1/30 s (at most 48). The ghost lays no wake and touches nothing.
  The path goes to the GPU as one uniform array; each box face tests itself against it in the vertex stage (a face's
  four corners share its centre, so the whole face lights as one): lit when the path runs over the face within
  `litAbove` 7 u, softened over `litMargin` 1.5 u past its rim, dimmer toward the far end by `litFade` 0.65. `faceLit`
  is the same test on the CPU, for the checks. New Path light tab; `litLine` draws the path for tuning.

**Measured** (`window.__lab.pathCheck()`, seed 7)

| Ride | Ghost vs real after 1 s held | Faces lit ahead (>= half) | Prediction cost a frame |
|---|---|---|---|
| Long straight rail, RT + stick 0.35 across | 0.000 u | 26, across 2 sides; the far side never | 0.3 ms |
| Test half-pipe, RT | 0.000 u | 19, a lane that curves up the wall and stops where you would get air | 1.0 ms |
| Quasicrystal, RT (guided) | 0.000 u | 2: the lane sits 3 u off a strut's axis, so only the faces you skim light | 2.0 ms |

**Into the game, what it would take.** `PrismLit` (`Docs/LIT.md`) is the game's shared prism light and already has the
right shape (a global uniform every prism reads, never a per-prism write: `Docs/PRISM_ANIMATION.md` 4.7), but it lights
whole prisms inside a cone, sphere or cylinder, in 8 shared slots. A path along faces is a new channel: a path uniform
and a per-face test in the prism shader (`PrismDestructionSight.hlsl` or its sibling), as the lab does. `Docs/LIT.md`
records why the skim field was cut: always on, and spoken only to its own pilot. The path light is both, so it must not
take a shared slot, and its colour must come from the colour set. The shader cannot be compiled or seen without Unity.

**Decisions for Garrett:** is the path light worth taking into the game; how far ahead (1.2 s, capped at 180 u); should
volumes glow more (raise `litAbove`); and do rivals see your path, or only you.

## Round 4 (2026-12-13, branch `claude/urchin-controls-lab`)

**Garrett, after round 3:** "use the in game camera settings and feel. i should not see the trail i am producing. the
cemara should not be so close. this movement is differnt speeds on a trail which is the reward for trail riding"

**What changed**

- **The game's camera, in every mode.** `UrchinCameraSettingsSO` is mode 0, a *fixed* camera: `CustomCameraController`
  hard-attaches it at `followOffset` (0, 0.83, -6.67), looking at the hull, up = the hull's up, no smoothing (the 0.2 s /
  5/s smoothing values apply only to a dynamic camera). GVT's "pull the camera in while riding" calls
  `CameraManager.SetNormalizedCloseCameraDistance`, whose body is commented out, so rides use the same 6.67. Lab rounds
  1–3 had this wrong: they pulled in to 5 on a ride, and round 3 put the flying camera at the hull. Round 4 ports the
  camera (×2.4 for the lab hull) plus `CameraFeel.Step`'s G: a 1.3 Hz spring (damping 0.7) that lags a push by up to 6%
  of the distance, and a neck tilt of up to 1.5° pitch / 3.5° roll (`CameraFeelConfig`). Flight tab: distance, height,
  field of view, feel strength.
- **You never see the trail you are producing.** The Urchin lays at the hull centre (`VesselPrismController` offset 0),
  but `waitTillOutsideSkimmer` keeps each new prism invisible for (skimmer 15 + prism 6) / speed, at most 2 s, and then
  `PrismScaleAnimator` grows it in at 5% a frame. By then it is 21 u behind you, well past the camera. The lab drew every
  prism full-size at once, which is what put the wake in your view. Flight tab: *Wake hides until clear*, *Skimmer length*.
- **Speed is the reward** (Rules → *Speed is the reward*, round 4 = on). Every ride takes the game's terrain speeds:
  - Rail: unchanged, `TrailFollower` friendly 300 × 0.75 = 225 on your own trail.
  - Surface (half-pipe): top = `BlockscapeFollower` friendly 300 × *Own-surface speed* 0.6 = 180 on your own surfaces.
    Pull, push and grip scale with (top / 90)², so you swing the same arcs, faster. The ride-height spring speeds up by
    √ of that.
  - Volume (guided flight): your speed rises from flight (65) toward 225 × *Own-volume speed* 0.5 = 112 as a line
    carries you. The pull's turn rate and lane pull scale with speed, so the path keeps its shape.
  - Anything not yours (another domain's, or flora with Rules → *Flora count as yours* off) drags you toward
    `HostileTerrainSpeed` 20.

**Feel (headless, Feel tab; your own scapes unless noted)**

| | Round 3 | Round 4 |
|---|---|---|
| Camera distance (lab u) | 0 flying, 12 rail, 16.8 surface | 16.1 everywhere (the game's 6.67 × 2.4) |
| Fresh wake on screen, five flight tapes | 86% (lab drew it at once) | **0%** straight / turn / loop / slalom; 54% only braking back over it (the game too) |
| Rail grind speed | 225 (3.5× flight) | 225 |
| Own gyroid surface, top speed | 93 | **217** (wobble 4.5 deg/s vs 1.9: about the same per metre) |
| Pump the 45 u test pipe, top speed | 60 | 89 (the pipe's size limits a pump) |
| Rock, let go in the pipe | 4 swings, settles 9.3 s | 9 swings, still going at 12 s |
| Own Time quasicrystal, speed mean (top) | 82 (97) | **84 (107)**; guided 68%, bend 12°, back on LT 1.0 u |
| Own nested gyroid, speed mean (top) | 83 (97) | 86 (106); guided 88%, bend 25°, back 1.4 u |
| Rival quasicrystal, speed mean | 82 | **47** (toward HostileTerrainSpeed 20) |

**Findings**

1. The game's Urchin camera is one fixed chase camera, and riding never pulls it in (see above). The lab's per-mode
   cameras are gone.
2. You never see your own fresh wake: the game hides each prism until you are clear of it. 0% of frames on four of
   five tapes. Braking into reverse flies you back over the trail you just laid, so it shows then, as in the game.
   No trail is laid while riding.
3. Speed is the reward: rail 225 > own surface up to 180 (217 downhill) > own volume up to 112 > flight 65 > anything
   not yours, 20.
4. Flora are another domain's, so riding them is a slog: the quasicrystal as found in the world averages 47 u/s, slower
   than flying. *Flora count as yours* runs them at your own speeds.
5. The faster half-pipe is as smooth per metre, but it is livelier: it rocks 9 times and is still swinging after 12 s.
   Your own spawnable gyroid only just holds its ride height at 180 (error 0.97 against a limit of 1; it failed at 1.45
   until the ride-height spring sped up with you). Making the whole floor follow faster made it worse (wobble 8.4, and
   the pump flew off the pipe), so it was not kept.
6. The Space volumes now pass the ride check, but only because flora slow you to 20. As your own they are as fast as
   Time's, so round 3's finding stands: one set of volume numbers does not fit every element.

**Checks:** `verify_lab.cjs` PASS (desktop + phone). The scorecard is unchanged (the rails are untouched). Prismscape
rules: Time all pass except the two planted defects, which fail as they should; Mass gyroid / Schwarz-P / Borromean are
still refused (0D) and the Mass quasicrystal still reads 2D, as in round 2.

**Not modelled:** the camera's hull-size G scaling, shake, kicks, impacts, drift rumble and breath; the player's
field-of-view setting (the lab uses 60°); the trail's speed-shaped spacing, boost gap and turn flare.

**Decisions needed (Garrett)**

1. Does the game's camera feel right now, and is the G lag welcome or noise? (Flight → *Camera feel*, 0 = rigid.)
2. Speed as the reward: are 225 / 180 / 112 the right ladder? (*Own-surface speed*, *Own-volume speed*.)
3. Should flora count as yours (fast), or stay another domain's (20 u/s)?
4. The half-pipe at speed rocks for longer. More rolling drag, or keep it lively?

## Round 3 (2026-12-13, branch `claude/urchin-controls-lab`)

**Garrett's request:** "there should be no z offset on the camera while flying. 1d, 2d and 3d prismscapes should each
control separately. the same controls as flying is good, but they should be 3 experiences that are tuned separately so
they each feel right. surfaces should be fun to move around like a marble in a half pipe. rails should be fun to grind
(they are feeling pretty good). 3d prismscapes should be as smooth of a navigation in any direction you point as we can
take you across the prism scape forward and reverse. so rails are fast, surfaces are fun, and volumes are closer to
flying but with a feeling like the quasicrystal or other network is helping guide you subtly."

The lab opens on the **Round 3 proposal**. The **Game today** button (Controls tab) switches every round 2 and round 3
key back to the shipped behaviour, so each experience can be compared with what bleeding-edge does.

### What was built

- **Camera, one per experience** (`flyCamBack/Up`, `railCamBack/Up`, `surfCamBack/Up/Gravity`, `volCamBack/Up`, game
  units, x2.4 for the lab hull).
  - Flying: **0 behind** (was `UrchinCameraSettingsSO.followOffset.z` 6.67), 0.83 up. The camera sits at the hull and
    looks down your nose; the hull is hidden.
  - The offset is smoothed in the hull's frame, not as a world position, so speed never opens a gap: 0 is really 0.
  - Rail: the game's close distance (5). Surface: 7 behind and 3.2 up, with the up halfway between the floor and the
    half-pipe's "up". Volume: the flying camera (0).
- **Each dimension its own ride and its own tab**: Rail 1D, Surface 2D, Volume 3D (plus Flight, Rules, Proposals,
  Abilities). The controls are the same everywhere (Same as flying).
- **Rail 1D**: unchanged from round 2 ("feeling pretty good"), with its own camera.
- **Surface 2D: the half-pipe marble** (`surfModel` 1; 0 = the game's `BlockscapeFollower`).
  - The floor is ONE smooth surface: a weighted blend of every prism of the scape within `hpKernel` x its spacing
    (normal = blended +Z, height = blended distance above their planes). Plates crossing it square and sheets above or
    far below fade out softly. The normal is low-passed (`hpSmooth` 20/s).
  - The floor you land on becomes "down" (`hpGravity` 60). It re-centres onto the floor under you at `hpBowlForget`
    0.4/s, and only on gentle ground, so a wall holds the old "down" and gives your speed back.
  - Momentum is carried round the curve (velocity and heading turn with the floor). Over a crest faster than `hpGrip`
    (300 u/s²) allows, or hanging under an overhang, you get air. You land back when you come down within reach.
  - RT pushes along your heading (`hpThrust` 70, fading to nothing at 90 u/s on your own surfaces and 70 on flora),
    full on the floor and nothing up a wall: a pump, not a rocket. LT backs you up.
  - Stick sideways turns the heading about the floor, and the roll turns 85% with it (`hpCarve`). The heading eases
    onto the line you roll along, forward or fakie (`hpFace`). Stick up/down pitches the nose (your aim) only.
  - The hull visibly rolls like a marble.
- **Volume 3D: guided flight** (`volModel` 1; 0 = the game marble on the skin).
  - You keep flying (the same `flyCore` as open space) at 1.15x flight speed, up to 35% faster while a line carries you.
  - Each prism offers a LINE (a strut: one axis 3x the next), a PLANE (a thin plate), or, for a block, the bonds to its
    nearest neighbours. This is read from the prism's scale, not its +Z.
  - When your course (forward, or backward on LT) is within `volCone` 30 deg of a line, the network turns you onto it
    at up to `volGuideRate` 70 deg/s (you turn at 90). It lets go 80% while you push the stick (`volYield`) and eases
    you into a lane 3 u off the strut (`volLane`, `volLaneRate`).
  - The felt line is low-passed (`volSmooth` 6/s) so struts sliding in and out of reach never jerk the nose.
  - Out of every prism's reach for 0.35 s and you are flying again; A leaves.
- **Rules** (`dimOfScape`, proposal 1): route a touch by the scape's majority dimension instead of each prism's own
  census.
- **Test pieces** in the garden: a half-pipe (radius 45, 320 long) and a bowl (radius 50), both declared Surface.
  Prisms are checker-shaded so a surface reads as it slides by.
- **Feel tab**: each experience measured on its own terms, the game today beside your numbers.
- The Prismscapes checks now run the ride each scape starts. Hooks added: `feel()`, `ROUND3`; `state()` reports the
  surface and volume.

### Feel (headless; Feel tab; game today vs round 3)

| Experience | Measure | Game today | Round 3 |
|---|---|---|---|
| Rail 1D | grind speed (x flight) | 3.5x | 3.5x |
| | bend hands-off % / thumb load | 0 / 0.81 | 100 / 0.04 |
| | over the edge / to the underside (s) | cannot / cannot | 0.9 / 1.6 |
| Surface 2D (test half-pipe) | rock: swings, height (x radius), settles | 0, 0.10, 0.6 s | 4, 0.67, 9.3 s |
| | pump (RT 8 s): height, air, landed back in | 1.92 (wraps onto the back of the pipe), 0, 0 | 1.24, 1, 1 |
| | carve (RT half, stick over 6 s): on % | 100 | 100 (3 swings up the walls) |
| | Time gyroid as your own: floor | out of reach 64%, hover error 18 u | wobble 1.9 deg/s, hover error 0.19 u |
| Volume 3D, Time quasicrystal | guided %, bend (max), back on LT | marble on the skin (hover error 3.2) | 68%, 12 deg (25), 0.9 u |
| Volume 3D, Time nested gyroid | guided %, bend (max), back on LT | marble, climbs the stack | 87%, 23 deg (44), 1.6 u |
| | fastest pull turn | | 68 deg/s |

### Findings

1. **The flying camera has no z offset and never trails.** The offset is smoothed in the hull's frame, so speed never
   opens a gap.
2. **The game rides surfaces and volumes as one marble, and it is not a half-pipe.**
   - There is no gravity: let go and you stop dead.
   - Pumping at the lip wraps you onto the back of the pipe.
   - On your own gyroid at 300 u/s it loses its ground prism 64% of the time.
3. **The half-pipe marble rocks, pumps and carves**, and holds the gyroid flora steadily. Walls always give your speed
   back because RT only pushes on the floor.
4. **Guided flight goes where you point.**
   - At Time it carries you 68-87% of the time, bends you 12-23 deg on average, and rides you back on LT within 2 u.
   - It never turns you faster than you can turn yourself.
   - The nested gyroid bends you more because you follow its curving sheets.
5. **Rails stay the fast one** (3.5x flight).
6. **At Space and Mass sizes the volumes need their own numbers.**
   - The reverse ride drifts 7.5-10 u off the way you came (Space quasicrystal and nested gyroid, Mass nested gyroid).
   - The Space nested gyroid carries you only 50% of the time.
   - The Mass flora still read 0D or the wrong dimension (round 2).
7. **One Space gyroid plant would give two rides.**
   - 44% of a Space gyroid colony reads 3D. Under the game's per-prism routing, touching those prisms starts guided
     flight and the rest the half-pipe.
   - Routing by the scape's majority (proposal) gives the plant one ride. At Time every scape reads one dimension.

**Element matrix, round 3 kernels**: Time passes on all five flora and every declared container; the planted scapes
fail as designed. Mass and Space fail where listed above.

### Checks

- `verify_lab.cjs`: PASS (desktop and phone; deterministic batch; no console errors).
- Screenshots read: first-person flight, the half-pipe mid-wall, guided flight through the quasicrystal and the nested
  gyroid, the Feel tab, the phone layout.

### Not modelled (added in round 3)

- The half-pipe marble and guided flight are **lab proposals**: nothing like them is in the game yet.
- Guided flight reads each prism's shape from its scale; the game's colliders and exact plate poses may differ.
- The test half-pipe and bowl are lab pieces, not game content.

### Decisions needed

1. Is the flying camera right at 0 (first-person), or should a little distance come back?
2. Surface: does the half-pipe feel right? Tune pull, push, grip and bowl memory, and say which to build.
3. Volume: is the guide subtle enough (cone 30 deg, turn 70 deg/s, lane 3 u)?
4. Should volumes be tuned per element (Space and Mass spacing is 2x Time)?
5. Route a touch by the scape (one ride per plant) or by each prism (the game today)?

## Round 2 (2026-12-12, branch `claude/urchin-controls-lab`)

**Garrett's decisions applied** (decision log, round 1): rail scheme = **Same as flying**. Round 2 opens on it. The
request: "make it a little easier to roll over the edge and around a curve in a 1D prismscape", and "fill the artifact
with 2D and 3D prismscapes so we can learn the rules and ensure that the environment respects them". Garrett added
mid-round: gyroid, Borromean and Schwarz-P are 2D; quasicrystal and nested gyroid are 3D.

### What was built

- **Three assists for Same as flying**, each a lab knob (Rail tab) with 0 = the game today. The **Round 2 proposal**
  button turns on carry 1, carve and round corners:
  - **Curve carry** (`curveCarry`): each frame the hull is turned by the rail's own turn since the last frame (parallel
    transport). Bends and the helix's twist swing your nose and up with them; the stick only adds to that.
  - **Edge roll** (`edgeMode`):
    - **Carve** (1): steer across the rail while moving and you roll round it toward where you point. Strongest at
      22 deg off the rail, none along it, none past 45 deg, so wide aims never carve.
    - **Lean** (2): while you look along the rail (within 35 deg), stick sideways rolls you round it and turns the nose
      a quarter as much.
    - Rate: `edgeRollRate` 120 deg/s, the rework's `railRollRate`.
  - **Round the corners** (`cornerRound`): rides a rounded box instead of the exact box support.
- **The ride height is now the game's** (`GVT.RideSurfaceOffset`): the prism's box support (1.5 u out on a face, 2.12 u
  over an edge) plus `rideSurfaceClearance` 1.5. Round 1 used a constant 3 u.
- **Prismscapes** (new drill *Rules: prismscape garden*; also in Free ride; header *Go to*), ported from bleeding-edge:
  - `PrismscapeTopology.DimensionOf`, line for line, on an index of every scape prism (`QuerySphere`, self counted).
  - `GunVesselTransformer.TryBeginRide`: 0D refused, 1D rail in laid order, 2D/3D marble.
  - `BlockscapeFollower`: authored +Z normal, hover spring, marble inertia, rim wrap, nearest-prism ground refresh, and
    the layered climb with stack eligibility. Code defaults; the prefab serializes only 300 / 20 u/s.
  - All in a new Surface tab, with the census constants and a **flora element** switch (0 Time/Charge, 1 Mass, 2 Space).
- **The scapes**: five flora at the game's sizes per element, plus declared containers and two planted defects.

  | Scape | How the game knows | Built from |
  |---|---|---|
  | Gyroid flora | census | TPMS gyroid, period 120 x LatticeScale, NN 7.79 x LS, LeafSize per element |
  | Schwarz-P flora | census | TPMS P, period 60 x LS, NN 5.45 x LS |
  | Borromean flora | census | three-disc stand-in at the fitted plate size and spacing (`BorromeanSurfaceData`) |
  | Quasicrystal flora | census | icosahedral cut-and-project, one strut per edge, edge 24 x LS (ball window 1.4: NN 0.526 edges, as in the game) |
  | Nested gyroid flora | `ILayeredPrismscape` | 7 sheets G = -1.2..1.2, period 240 x LS, struts along the gradient (odd stack) |
  | Spawnable gyroid | Trail declares 2D | `SpawnableGyroid.cs:77` (sizes: the Time gyroid flora's) |
  | Cell environment block | Trail declares 3D | `CellEnvironmentSpawnableBase.cs:209` |
  | Ruins | a Trail of one per prism | `SkeinController.Ruins.cs` |
  | Flat wall | Trail declares 2D | a wall |
  | *Planted: wall in a default Trail* | `new Trail()` = 1D | must FAIL (kernel) |
  | *Planted: gyroid with Z in the surface* | census | must FAIL (normals) |

- **Prismscapes tab**: the rules each column checks, an element matrix, and a row per scape. The columns are:
  - **reads as**: the dimension histogram, which must be 90 % the design's.
  - **kernel**: every prism must start the ride the design calls for.
  - **normals**: 95 % of +Z within 25 deg of the true normal.
  - **reach**: every prism has a neighbour within ground reach, and the scape is one island.
  - **stack**: sheet +Z points up the stack, and the next sheet is in reach.
  - **ride**: a scripted 6 s marble ride that is never out of reach, with hover error under 1.5 u over the sheet.
    Layered scapes must climb.

Sizes came from a read of the flora assets and assemblers (element LeafSize/LatticeScale in
`Assets/_SO_Assets/Lifeforms/<X> Flora <El>.asset`; spacings measured on the game's own tables). The lab's sampler was
calibrated to them: gyroid census 30 vs the game's ~31, Schwarz-P 18 vs ~22, quasicrystal Mass 12 vs 12 and Time 336 vs
~390.

### Scorecard (rails, `runBatch()`, seeds 1-3; new columns in bold)

| Scheme | Thumb load | Ahead held % | **Bend hands-off %** | **Over edge s** | **To underside s** | **Edge bump u** | Aim s | Aim s rookie | Reversals |
|---|---|---|---|---|---|---|---|---|---|
| Shipped (as built) | 1.00 | 100 | 0 | 0.8 | 1.5 | 0.62 | 0.2 | 4.2 | 0 |
| Hold aim | 0 | 100 | 100 | 0.7 | 1.5 | 0.62 | 0.7 | 1.0 | 0 |
| Same as flying (game today) | 0.81 | 100 | 0 | 5 (cannot) | 5 (cannot) | 0.09 | 0.9 | 4.8 | 7 |
| + curve carry | 0.01 | 100 | **100** | 5 | 5 | 0.09 | 0.9 | 4.8 | 3 |
| **+ carry + carve + round corners** (the proposal) | 0.04 | 100 | **100** | **0.9** | **1.6** | 0.08 | 1.3 | 4.8 | 3 |
| + carry + lean + round corners | 0.05 | 100 | 100 | 1.0 | 3.2 | 0.08 | 1.0 | 4.3 | 5 |

Over edge / to underside = seconds to orbit the rail 90 / 180 deg and hold it 0.3 s while riding with RT. Edge bump =
how far the ride height rises and falls on the way round. The other round 1 columns are unchanged.

### Prismscapes: the element matrix (flora, `elementMatrix()`)

| Flora | Design | Time / Charge | Mass | Space |
|---|---|---|---|---|
| Gyroid | 2D | 2D 100 % PASS | **0D 65 %**, 2D 35 % FAIL | 2D 56 %, **3D 44 %** FAIL (reads) |
| Schwarz-P | 2D | 2D 100 % PASS | **0D 100 % FAIL (refused)** | 2D 100 % PASS |
| Borromean | 2D | 2D 100 % PASS | **0D 100 % FAIL (refused)** | 2D 100 % PASS |
| Quasicrystal | 3D | 3D 100 % PASS* | **2D 100 %** FAIL (reads) | 3D 100 % PASS* |
| Nested gyroid | 3D | 3D PASS (climbs) | 3D FAIL (reach: 52 islands) | 3D PASS |

\*The quasicrystal's ride is not counted. It is a volume of thin struts, the marble's floor is each strut's +Z, and the
game poses a strut only by its bond (+X); how it is rolled about the bond was not read.

The other scapes (flora at Time):

| Scape | Result |
|---|---|
| Ruins | 0D, refused: PASS |
| Cell block | 3D: PASS |
| Planted default-Trail wall | slides as a RAIL with 66 u hops: **FAIL, as planted** |
| Planted bad normals | 0 % on the normal: **FAIL, as planted** |
| Flat wall and spawnable gyroid | **FAIL on the ride**: see finding 5 |

### Found

1. **On one thumb, Same as flying cannot get over the edge.** `RideSurfaceOffset` puts you on the face your up points
   at, and the two-stick path changes that face with roll. The one-thumb sphere has no roll. Carve or lean fixes it
   (0.9 s to the side face).
2. **Every bend is steered by hand.** Thumb load is 0.81 on a 200 u bend. Curve carry makes it 0.01: hands-off, the nose
   stays ahead 100 % of the time (0 % today).
3. **Carve vs lean.** Carve reaches the underside in 1.6 s but slows a skilled 40 deg aim from 0.9 s to 1.3 s. Lean
   leaves aim at 1.0 s but takes 3.2 s to reach the underside. The proposal picks carve.
4. **Mass flora are mostly unrideable.** Flora carry no Trail (`Prism.Initialize` nulls it), so the census decides. At
   Mass sizes the census radius (3 x the largest LeafSize) is shorter than the spacing:
   - Schwarz-P: 9.1 u radius against 14.7 u spacing.
   - Borromean: 9.0 u against 11.8 u.

   Every prism reads 0D and the Urchin is refused. The Mass gyroid reads 0D on two prisms in three.
5. **The marble flies off your own surfaces.** Rim wrap turns the floor at `normalTrackingRate` 5/s:
   - At the flora's 20 u/s it holds a sheet.
   - At 60 u/s a flat wall is out of reach 21 % of the time.
   - At your own surfaces' 300 u/s, 93 %.

   Normal and hover tracking at 40/s hold it even at 300.
6. **Two species read the wrong dimension at some elements.** These ride the same marble, so the ride is unaffected;
   anything else that reads the dimension sees the wrong one.
   - Quasicrystal at Mass reads 2D: a 42 u census radius on a 46 u lattice.
   - A Space gyroid colony reads 3D on 44 %: a 120 u radius on a 25 u spacing.
7. **The Mass nested gyroid has gaps the marble cannot cross.** Its sheet spacing (~33 u) is wider than the ground reach
   (2.5 x 11.5 + 2 = 31 u), so the copy breaks into 52 islands. This is uncertain: the game fits plate clearance and may
   shrink plates further.

### Checked

- `verify_lab.cjs` PASS (desktop and phone, no console errors, deterministic batch). It ran on a copy with three.js
  routed locally.
- `runBatch()` and `elementMatrix()` run headless (0.3 s and 0.9 s). Both planted scapes read FAIL, and the rail
  planted row still reads mirror YES. Parked drift is 0 for every scheme.
- Screenshots read: a carve on the long straight, rolling the Time gyroid (ground prism and normal drawn), the nested
  gyroid, and the Space quasicrystal.
- Not checked: a real gamepad, and the game itself. The Mass and Space flora findings are census arithmetic on copies
  at the game's sizes, not counts from a running cell.

### What the lab does NOT model (round 2 additions)

- The flora are copies at the game's sizes and spacings, not its tilings. The Borromean membrane is a three-disc
  stand-in.
- Rail prisms are not in the spatial index, so a marble cannot hop from a surface onto a rail.
- There is no surface payoff: no grow, restore or steal.
- A single flora plant alone is not modelled (the census on one plant is lower than on a colony patch).

### Decision needed (designer)

1. **Edge roll:** carve, lean, or neither.
2. **Curve carry:** on, and at what share.
3. **Round corners:** yes or no.
4. **Mass flora:** what should a Mass flora read as? Options:
   - Fix the plates or the spacing.
   - Declare the dimension on the plant, the way `ILayeredPrismscape` declares the nested gyroid.
   - Scale the census radius to spacing rather than leaf.
5. **Own-surface speed:** should 300 u/s keep a sheet, by faster tracking or a speed cap on surfaces?

Record each choice in the Decisions tab. Nothing in the game changes until then.

## Round 1 (2026-12-12, branch `claude/urchin-controls-lab`)

### What was built

- The shipped one-thumb sphere, ported from `GunVesselTransformer` on bleeding-edge `958b436`: free flight
  (`Pitch` / `Yaw` with no roll, throttle `RT - LT`, `DefaultMinimumSpeed 0`), the latch seed (`SeedTrailRide`), the
  grind (`Slide`, `TrailFollower.RideTheTrail`: inertia 6, tracking 5, own 300 / rival 20 u/s x 0.75), the rail aim
  (`RailAim`), the re-face rule (`UpdateRailFacing`), the end launch (x1.2, grace 0.35 s, bleed 36 u/s) and the
  no-lag nose with its 135 deg/s catch-up cap (`NoLagFraction`). Stick curve: `BaseInputStrategy.Ease(2x)`.
- Five rail schemes, switchable live (header or Controls tab). Off a rail every scheme flies the shipped sphere.

  | # | Scheme | Stick on a rail | Status |
  |---|---|---|---|
  | 0 | **Shipped (as built)** | x rolls round the rail (about the trail's index axis); y is an absolute point on the 180 deg arc, centre = side | the game today |
  | 1 | **Hold aim** | same arc, but y moves the aim at a rate and it stays; latch looking ahead; aim past the side with no trigger = forward swaps | proposal |
  | 2 | **Look ahead, aim on X** | nose always ahead; hold X and y sweeps the aim; release fires Snipe and the nose returns; flick down (no trigger) turns round | proposal |
  | 3 | **Twin-stick aim** | left x rolls, flick down turns round; right stick looks (135 deg sideways, 60 up), springs back | proposal (not one-thumb on a rail) |
  | 4 | **Same as flying** | pitch and yaw as in open space; the rail carries you; forward flips past broadside (0.35 hysteresis) | proposal (the pre-rework ride on one thumb) |

- Drills by the element rule (`/labmaker` 1.5): **Time** rail race (rings threaded by riding and by aimed exits),
  **Space** Snipe crystals from the ring rail (60 s), **Mass** ride your own wake and Make Trail (60 s).
  **Charge (dogfight) is not built**: Burst has no aim, so it tests nothing about these controls.
- Gamepad (the game's mapping, Y negated), the game's keyboard keys plus E/C/R extras, touch sticks and buttons.
- `window.__lab` (alias `__urchinLab`) with the manual clock, seeded `reset`, `score`, `state`, `runBatch`.

### Scorecard (round 1, measured with `runBatch()` at shipped numbers, seeds 1-3)

| Scheme | Look-ahead % | Latch swing deg | Thumb load | Ahead held % | Aim s skilled | Aim s rookie | Reversals | Roll mirrored | Exit error deg | Parked drift u |
|---|---|---|---|---|---|---|---|---|---|---|
| Shipped (as built) | 0 | 63.5 | 1.00 | 100 | 0.2 | 4.2 | 0 | **YES** | 80.6 | 0 |
| Shipped, linear stick | 0 | 63.5 | 1.00 | 100 | 0.2 | 4.2 | 0 | **YES** | 80.6 | 0 |
| Hold aim | 100 | 24.2 | 0 | 100 | 0.7 | 1.0 | 0 | no | 0 | 0 |
| Look ahead, aim on X | 100 | 24.2 | 0 | 100 | 0.7 | 1.0 | 0 | no | 0 | 0 |
| Twin-stick aim | 100 | 24.2 | 0 | 100 | 0.6 | 3.3 | 0 | no | 0 | 0 |
| Same as flying | 66.7 | 0 | 0.81 | 100 | 0.9 | 4.8 | 3 | no roll | 10 | 0 |
| *Planted: Hold aim rolling about the index axis* | 100 | 24.2 | 0 | 100 | 0.7 | 1.0 | 0 | **YES** | 0 | 0 |

Columns: look-ahead = % of a hands-off ride (RT held) with the nose within 30 deg of travel; latch swing = nose swing in
the first 0.5 s after latching; thumb load = mean stick a skilled pilot needs to keep the nose ahead round a 200 u bend;
aim = seconds to put the nose on a direction 40/70/110/135 deg off the rail and hold it 0.3 s (5 = never; rookie = 0.2 s
reaction + 0.15 wobble); reversals = ride reversals while a trigger was held; roll mirrored = stick right orbits the
other way when riding against the trail's laid order; exit error = angle between the flight after running off a rail
and the rail's exit line. The latch swing of 24 deg in schemes 1-3 is the seeded 10-40 deg dive the pilot latched with.

### Found (hypotheses from the code, each measured by a column; fly them to confirm)

1. **Centre stick looks sideways on a rail** (look-ahead 0 %, thumb load 1.0). `RailAim` maps stick y to an absolute
   angle; at rest the nose and camera look straight out from the rail, so a hands-off ride is watched side-on and
   seeing ahead means holding the stick fully up the whole ride.
2. **Latching swings the camera** (63.5 deg in 0.5 s, toward 90). `SeedTrailRide` resets chirality to 1; the next
   `RailAim` targets the side pose.
3. **Running off the end throws you sideways** (exit error 80.6 deg). The launch hands free flight 1.2 x the grind speed
   and free flight flies the nose, which is side-on.
4. **Roll is mirrored on half the rails.** `RailAim` rolls about `RibbonAxis()` (index order), not the way you face.
   Your own wake ridden back is always ridden against its index order. The planted control row proves the column sees it.
5. **Half stick barely moves an absolute aim** (`Ease(2x)`: half stick = 29 % = 26 deg of arc). The skilled column
   cannot show it (the pilot inverts the curve); the rookie column shows any wobble is aim error on an absolute map.
6. **Neither trigger = full stop in open space** (`DefaultMinimumSpeed 0`). Felt, not scored; Flight > Idle cruise tries a fix.
7. **Doc vs code keys:** `URCHIN_REWORK.md` says W = forward and R = Make Trail; `KeyboardInputStrategy` has W/S as
   pitch, Right Shift as forward and T for Make Trail.

**Same as flying** shows the old trade: no swing and no mirror, but the pilot steers every bend (load 0.81) and looking
past broadside reverses the ride (3 reversals).

### Checked

- `node .claude/skills/labmaker/verify_lab.cjs` PASS (desktop 1600x900 and phone; no console errors; hooks; SPEC in
  range; manual clock; deterministic batch across two loads), run on a copy with three.js routed to a local r128
  (the CDN is not reachable from the build container). Screenshots read: desktop, phone, and a 4 s ride of schemes 0 and 1.
- Drills driven headless: the ring rail latches at 0.6 s in Snipe; the race's straight flows into the sweeper; Make
  Trail is laid and ridden in the Mass drill.
- Parked drift is 0 for every scheme (the control). The planted defect reads "YES".
- Not checked: a real gamepad in the claude.ai viewer (the Gamepad API may be blocked there; open the repo file in Chrome).

### What the lab does NOT model

Colliders (latching is a 4.5 u distance test), the Catmull-Rom spline and hole bridging, the 2D surface ride, prism
growth and stealing, Mend, Lime Sense, Turncoat, the energy volley, boost, drift, impacts, `StepTowardTarget` (a lab
exponential chase), `CameraManager` (a chase camera from `UrchinCameraSettingsSO`'s offset), the game's AIPilot (the
scorecard's pilots are the lab's), and the real courses (Skein, Regatta, Brood Rush).

### Decision needed (designer)

Which rail scheme, or which mix (for example Hold aim's rate stick with Look ahead's return-to-ahead), and whether open
space should cruise with no trigger. Record it in the page's Decisions tab; the next round reads the log first. Nothing
in the game changes until then: a pick graduates to `GunVesselTransformer` with an edit-mode test per column
(`/labmaker` 7).
