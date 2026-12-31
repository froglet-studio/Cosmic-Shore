# Track Forge rollout plan: Scarab Rally, Skim Race, Switchback

A plan to decide from. Nothing here is built. Asked by Yash, 2026-12-30: bring the Track Forge way of making a track
(one closed 3D curve after a real circuit, never planar, never symmetric, harder and faster with intensity;
`Docs/Studios/TRACK_FORGE.md`) to the Time games of the Scarab, the Squirrel and the Dolphin, one at a time, safely,
with the environments left as they are.

Read for this plan: `TRACK_FORGE.md`, `TrackForge/track.js`, `ScarabRallyTrackForge.cs`, `SCARABRALLY.md`,
`SKIMRACE.md`, `SWITCHBACK.md`, `SpawnableWaypointTrack.cs`, `SwitchbackCourse.cs`, `SwitchbackCourseSource.cs`, the
Skim Race track and fingerprint generators, and the Scarab entry in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.
**Not verified here:** nothing ran in Unity, and `who_works_where.py` returned nothing in this container (it holds one
branch, 50 commits deep), so the "who" column below is read from the docs and approvals and must be re-run at the
start of each build session.

## 1. The short answer

| Game | How much Track Forge improves it | Risk | Recommendation |
|---|---|---|---|
| Scarab Rally | Most. Its four circuits are a circle and three stars that map onto themselves. | Medium: built already, behind a switch, six open findings. | First. Fix the tool, re-author, fly, then turn on. |
| Skim Race | Mixed. I1 (flat octagon) and I3 (flat dumbbell) gain a lot; I2 some; I4 "Relativity" is already a 3D, measured, not-symmetric knot. | High: the most things stand on the ribbon, and three AI policies are tuned to today's maps. | Second, **per intensity**: I1 and I3 first, I4 kept unless Yash wants it replaced. |
| Switchback | Least. Its course is already 3D, never planar and never symmetric, and it is a new course every race. | Highest design risk: a fixed authored course replaces a random one. | Last, and only after Yash and Garrett answer question 5.3. |

## 2. Per game

### 2.1 Scarab Rally (Scarab)

**Fed today:** `ScarabRallyTrackForge.LapFor` is the one place that picks the lap: the old circuit
(`ScarabRallyCircuit.Build`) or the authored Track Forge lap (`ScarabRallyTrackForgeData.cs`, written by
`author_scarab_rally_track_forge_assets.py`). Road, kerbs, walls, berms, scenery, ruins, rings and the card preview all
read the lap. The switch (`raceTrackForgeLaps`) is off. **The smallest change is already made;** what is left is
deciding and re-tuning.

**What assumes the old shape, and my recommendation for each finding:**

| Finding | Why it matters | Recommendation |
|---|---|---|
| I3 and I4 races are 17,540 and 18,712 u against 10,094 and 12,382 u | Nearly twice the race time on the same laps (3, 3, 2, 2) | Keep the lap counts. Give the tool a lap-length target (section 4) so each lap lands within about 15% of today's. Cutting to 1 lap would also fit the length, but a 1-lap race is no longer a circuit you learn. |
| No juke walls at any intensity (laps are 1-2% straight; a wall pair needs 190-340 u of straight) | The juke is the Scarab's verb and the walls are the mode's obstacles since the I1-I3 stones were switched off | Do not loosen the wall rule. Give the tool a share of straight road per intensity so the rule fires as written: 0, 2, 4, 6 pairs as today. |
| Two to three times the road prisms, mostly berms (1,840 and 1,914 berm prisms at I3, I4) | Prism budget; and the locked rule says performance never changes the design | First fix the berm rule (next row), then count again, then measure frame time in Unity. Any cut after that is a design call: Yash's yes and `Design-approved-by:` in the commit. |
| Berms stand beside bends that go mostly up or down (a crest, a dip) | A berm beside a crest is wrong, not a tuning choice | Lay a berm only where the sideways part of the bend is tighter than the 320 u rule. This alone should remove a third to two thirds of them. |
| No straight behind the start ring; seats sit 30-41 u off the line | Seats may face a kerb | The tool lays a start straight (section 4): 280 u behind ring 0, as the circuits have. |
| A lap is a fixed size and falls back to the old circuit if the shell's inner edge is above about 484 u | A silent fallback hides a bad build | Keep the fallback (it is the safe side), keep its console warning, and add a test that the shipped scene's shell fits all four laps. Do not scale a lap at run time: it would move corners under their floor. |
| I1 reads as tight as 154 u over the road's own 48 u | Small ripples in the line | The tool smooths at the road's sample length for this game. |
| The AI has never flown these laps | AI Scarabs may miss corner rings | Race the shipped AI on all four laps automatically (the road harness, then the editor) before the switch goes on. AI commits name their `Plan step:`. |
| Authoring with `--confirmed` turns on both the switch's default and the card preview | "Confirmed in the tool" is not "flown in the game" | Split them: `Confirmed` (Yash picked this line) and a second constant for "on by default", set only after the Unity checklist passes. |

**Pros:** removes the only clearly symmetric Time tracks; the code path and 15 negative controls exist; the circuits
stay as the fallback. **Cons:** the circuits were finished only on 2026-12-29 and their walls, berms and start were
tuned to long straights; every one of those needs the re-tune above before the laps are better than what ships.

### 2.2 Skim Race (Squirrel)

**Fed today:** not code but scene data. `MinigameSkimRace.unity` holds one `SpawnableWaypointTrack` with, per
intensity: `waypoints`, `useSplinePerIntensity`, `waypointUps` (the ribbon's roll), `crystalsPerLap`,
`markedWaypoints`; the crystal anchors are on the scene's `CrystalManager`; laps (3, 3, 1, 1) are on the turn monitor.
A baked copy in `SkimRaceWaypointTrack.prefab` feeds the card preview. I4 has its own generator with a `--check`
(`author_skimrace_relativity_track.py`). Shapes: I1 flat octagon r 700, I2 tilted undulating loop, I3 flat dumbbell
(9,846 u, out to x = -3,500), I4 Relativity (12,345 u, five passes through the nucleus, every lobe different).

**Smallest change:** a generator (`author_skimrace_track_forge_assets.py`, same pattern as Scarab's) that writes a
second, authored set of the same five lists plus anchors and crystals per lap, and **one seam** where the track's lists
are read, chosen by a serialized switch **per intensity**. The scene's own lists are not touched, so "off" is exactly
today's race. The build session must first count every reader of those lists (hoops, set pieces, ruins, lifeform
sites, the AI's course source, the fingerprint, the flight recorders, the preview) and prove they all go through the
seam.

**What assumes the old shape:**
- **The start.** All four loops begin at the shared spawns (700, ~0, -200) facing +Z with the ribbon flat. A forge lap
  must pass there the same way.
- **The AI.** The I1, I2 and I4 policies are each tuned to a map fingerprint (`skimrace_track_fingerprint.py`). A new
  map makes the game fall back to the general policy and the `--check` say "retune needed". Froglet Compute is paused,
  so the retune cannot be queued today. This is the largest cost of changing Skim Race.
- **Things laid round the ribbon:** rings on the skim line (the face changes 2, 4, 6 times a lap), set pieces (a slot
  every 200/170/150 u, lanes off every other pass), I4's seven ruins (25 legs, nothing in the nucleus), lifeform sites
  (clear lane 250 u at I1 to 35 u at I4). All are rules, so they should follow a new ribbon, but each has tests on the
  shipped track (`SkimRaceRelativityTrackTests`, `SkimRaceRuinsShippedTrackTests`, the hoops and set-piece tests).
- **Race length:** the target is crystals per lap x laps, so a new lap needs its own anchor count.
- **Low-end phones:** `Docs/Reports/SKIM_RACE_LOW_END_2026-12-27.md` was measured on today's ribbons (848 to 1,015
  prisms). A longer ribbon is more prisms.
- **Multiplayer:** authored numbers, no seed, so peers agree, as today.

**Pros:** I1 and I3 are flat and symmetric, exactly what Garrett's rule removes; the Squirrel is the vessel a rolling,
twisting ribbon suits best, and `waypointUps` already carries the roll. **Cons:** Yash's own view is that these
layouts are good; I4 already meets the rule and has a month of scenery, ruins and AI work fitted to it; every forge
intensity costs an AI retune that cannot be queued while Compute is paused; the tool's Skim Race corner floors and
shell are lab numbers the game never stated.

### 2.3 Switchback (Dolphin)

**Fed today:** `SwitchbackCourseSource.Build` calls `SwitchbackCourse.Generate(seed, settings)`: an **open** chain of
26 gates walked through the shell (480 to 1,080 u), a new one each race (the host can fix the seed). The server sends
the gates themselves, never the seed. Doors, keys, block fields, movers and I4's ruins are laid from the gates
(`SwitchbackBlastRun`, `SwitchbackFeatureLayout`).

**Smallest change:** inside `Build`, when the switch is on and an authored gate list exists for that intensity and
fits the shell, return it in place of the walk. Because the server already broadcasts geometry, multiplayer needs no
change. Everything laid from gates follows.

**What assumes the old shape:**
- **Fair start:** gate 1 sits on the spawn ring's pole (straight up, 620 u) so every pilot is equally far from it.
- **Caps held by construction** and swept over 400 seeds x 4 intensities: ordinary corners 40-55 degrees, a hairpin
  (90-150) every second corner from I2, the ring after a hairpin faces the arriving line, a gate never stands edge-on,
  legs of 360-720 u (the AI needs about 360 u to line up), no two gates closer than 180-260 u. An authored course has to
  pass the same caps as a test, since no walk guarantees them.
- **The ladder is a teaching order** (I1 fly, I2 carve, I3 charge economy, I4 gauntlet) and this is the Dolphin's AI
  training game. One recipe scaled by the tool's ladder is a different idea of intensity.
- **26 gates** is the end-game target, authored in one place.
- **The seed picker** (RANDOM / FIXED) means nothing when a fixed course is on.
- **No ribbon:** a 3D line is only seen through where the gates stand (TRACK_FORGE.md, open question 4).

**Pros:** a course that can be learned and named (after Laguna Seca), one rule for every Time game.
**Cons:** it gives up a new course every race, which is the thing no other Time game has; the walk already meets
"3D, not planar, not symmetric"; the AI was tuned across random courses and would be judged on one. **Honest view:**
Track Forge improves Switchback least. If it goes ahead, the safer form is the forge course as one more choice beside
RANDOM and FIXED, not a replacement.

## 3. The best secure way (the same pattern for every game)

1. **A serialized switch, off** until Yash has flown it. Per intensity where the game allows (Skim Race). "Confirmed
   in the tool" and "on by default" are two separate values.
2. **The old layout stays** in code or scene and is what "off" races, bit for bit. A test proves "off" is unchanged.
3. **Authored numbers, never a second copy of the maths.** One recipe line in `Tools/Build/track_forge/<game>_recipe.json`,
   a generator that runs `track.js`, and a `--check` that fails on stale or hand-edited data, added to the ship gates.
4. **Tests with negative controls:** each rule the mode needs (fits the shell, corner floor, start on the line, caps,
   strands apart, anchors on the ribbon) has a control shape that must fail it.
5. **One game per session, one merge into `Ys-work` per game.** A new session starts from a short hand-over note.
6. **Lanes and approvals, every session:** `git fetch origin`, `who_works_where.py query <paths>`,
   `approvals.py check --me Yash` (exit 2 stops the work), an `approvals.py add --to <person>` entry for each person
   whose work is re-tuned, and "Affects:" in the commit. `Docs/TEAM.json` names **no owner** for any of the three modes.
   From the docs: Scarab Rally (lane `scarabrally`) is shared with beautifulb628 (the I1-I3 obstacles) and its
   approvals go to Garrett; Skim Race carries Garrett's rings, Bidipta's cell life and Yash's set pieces;
   Switchback's approvals are addressed to Yash, with a commit by Shombith.
7. **The verify rule:** `unity_refcompile/run.sh`, `ship/gates.sh`, `check_agent_first.py`, `check_perf_design.py`,
   and an entry per game in `Docs/UNITY_VERIFICATION_CHECKLIST.md`. Never claim a check that did not run.
8. **"Done" before the switch is on by default:** the checklist ticked in Unity at I1 to I4 (start seats, objects,
   frame rate against the old layout, AI finishes every race, two peers see the same track), race time within the
   agreed band, the prism count agreed, and Yash's yes in the commit.
9. **Going back:** untick the switch (one field, no code). If it is already on by default, set the default constant
   back and re-run the generator's `--check`. The old layout is never deleted in this rollout.

## 4. Proposed changes to the tool first

**Made 2026-12-30** (Yash: "make the tool changes"): the start straight, the share of straight road, the lap-length
target and the smoothing, on by default for the Scarab only. The other three rows are still proposals. The Scarab
findings in section 2 were measured before this; the new numbers are in `SCARABRALLY.md`, "The Track Forge laps".

| Proposal | Fixes |
|---|---|
| A start straight per game (length behind and ahead of station 0) | Scarab seats; Skim Race's shared spawn |
| A share of straight road per intensity, with a minimum run length | Scarab's juke walls; anything dressed on straights (Slingshot, Redline later) |
| A lap-length target per intensity (default: today's lap, within 15%) | Race time staying near today's on today's lap counts |
| Smoothing at the game's own sample length | Scarab I1 ripples |
| A fixed start pose (point, heading, up) and a "passes through" point | Skim Race's spawns at (700, 0, -200) |
| For open courses: gate-chain checks (turn per corner, leg length, separation, first gate on the pole) | Switchback's caps |
| Report prisms per layer against the shipped layout on the Confirm tab | Seeing the budget before building |

These should land, with `check.cjs` cases, **before** Yash confirms the Scarab recipe; otherwise the confirmed line
has to be re-made.

## 5. Order, and what each step must prove

| Step | Work | Proves, before the next starts |
|---|---|---|
| 0 | Tool changes of section 4 (artifact only, no game code) | `check.cjs` passes; Yash confirms a Scarab recipe in the tool |
| 1 | Scarab Rally: re-author from the confirmed line, fix the berm rule, split confirmed from default, AI races | Checklist ticked in Unity; race time and prisms inside the agreed band; walls back at I2-I4; the pattern works end to end |
| 2 | Scarab on by default (its own small commit) | A week, or Yash's word, with no need to go back |
| 3 | Skim Race I1 and I3 behind per-intensity switches | Every reader goes through the seam; "off" is unchanged; the general AI policy finishes; low-end frame time holds |
| 4 | Skim Race I2, then the I4 decision | The AI retune path exists (Compute back, or another automatic route) |
| 5 | Switchback, only if question 3 below is a yes | The authored course passes the walk's own caps as tests |

### Questions that are Yash's or Garrett's

1. **Race length:** keep today's lap counts and shorten the forge laps (recommended), or keep the long laps?
2. **Scarab prisms:** after the berm fix, is a road with more prisms than today acceptable if the frame rate holds?
3. **Switchback:** replace the random course, add the forge course as a choice beside RANDOM and FIXED, or leave
   Switchback out? (Garrett's rule is met by the walk already.)
4. **Skim Race I4:** keep Relativity (recommended) or replace it so one recipe makes all four?
5. **One recipe for four intensities** is Garrett's ask. Is a per-intensity switch (some rungs old, some forge) fine
   during the rollout, and fine to ship?
6. **Skim Race AI:** with Compute paused, is flying the forge maps on the general policy acceptable until a retune?
7. **Garrett:** the Scarab circuits and the Skim Race rings carry his decisions. Does he want to see each game's laps
   in the tool before they are built?
