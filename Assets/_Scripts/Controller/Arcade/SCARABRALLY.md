# Scarab Rally - Technical Documentation

> **Status.** Reworked 2026-12-29 (Yash, `claude/scarab-rally-intensity-rework`): four closed circuits built like Skim
> Race's ladder, a road of prisms, juke walls, scenery in Blue and NEEDLE in the seat. The circuit, road and scenery
> were compiled and RUN outside the editor (`bash Tools/Build/scarab_rally_road_harness/run.sh --self-test`: 53 tests
> and ten negative controls), and the whole project passes the reference compile. **Nothing here has been run in the
> Unity editor**, and nobody has flown it: `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Scarab Rally circuits".

## Overview

`GameModes.ScarabRally = 72` is the **Scarab's Time card**: a ring race with no ball. Garrett, 2026-10-27:
"a proper ring race for scarab that doesn't rely on the ball at all but has the scarab racing around the map using
the throttle drift and juke mechanics similar to sparrows game." Scarab Scramble stays the Scarab's ball game and
is now its **Mass** card (`ModeGenre`).

A closed circuit of switch rings stands in the barren race cell, every pilot flies it in order for the rung's laps,
and the first DOMAIN whose lead runner threads the last ring wins (golf: finish time).

## The 2026-12-29 rework (Yash): what was asked, and what was built

| Asked | Built | Where |
|---|---|---|
| Four intensities for Skim Race's audiences: I1 very beginner friendly (a simple circular layout, a few objects), I2 experienced gamer (comparable to Skim Race's I2, more objects), I3 pro, I4 legendary | Four closed circuits with Skim Race's four race lengths: 24 / 30 / 28 / 26 rings | `ScarabRallyCircuit` |
| A well-defined, readable track made with prisms that does not look like Skim Race's and is designed round the Scarab's movement | A road to fly INSIDE (Skim Race lays a plate to ride over): kerb studs, floor chevrons, berms outside the corners | `ScarabRallyRoad` |
| At the higher intensities the roll (the juke: a 40 u sideways dash with a 360 degree roll) is needed to dodge obstacles, not only to pass rings | Juke walls: pairs of slabs that close one half of the road and then the other. 2 / 4 / 6 pairs a lap from I2; from I3 they overlap the centre line and carry danger bars | `ScarabRallyRoad.LayWalls` |
| "4 occurrences like in Skim Race, to try distances, based on intensity" | Read as: four per-intensity course LENGTHS, Skim Race's own four targets. Each rung has its own lap length and lap count (the table below) | `ScarabRallyCourseSource.AuthoredGateTarget` |
| Environmental objects in shades of Blue with a slight tint of Jade, Gold and Ruby, so the real rings and switches stand out | Road, walls and berms are Blue prisms. The scenery and the I4 ruins wear the Skim Race session's scenery paint (`Time Game Scenery Look`: Blue with a 0.22 tint of each prism's own colour), set on the controller. The chevrons alone are plain Jade, Ruby and Gold, one colour a ring leg | `scarabSceneryLook`, `ScarabRallyController.ResolveSceneryLook` |
| A pilot auto-selected for this Time game, so the sight on LB makes the rings more visible | NEEDLE is seated for the local pilot and its sight marks every gate ring. Both are the Skim Race session's work (`claude/skim-race-env-colour-pilot`), which already lists Scarab Rally; nothing was added here | `CallsignSetSO.objectiveSights`, `NeedleSight` |

**Interpretations to confirm.** (1) "4 occurrences" as four race lengths. (2) The tint is the Skim Race session's
paint, worn by the scenery and the ruins only; the road, walls and berms are plain Blue prisms, so that an obstacle
reads as an obstacle. With no look on the controller the scenery falls back to a recolour by domain (each piece's
main colour Blue, its accent kept: `ScarabRallyScenery.Recolour`). The scene's cell config is shared with other races
and was not given the look, so the cell's own flora and fauna are not tinted here. (3) Skim Race's cell life per
intensity (flora and fauna configs tied to its ribbon) is NOT brought over.

## The loop, in the Scarab's own terms

| Verb | What it is (`SCARAB.md` §3) | What the course asks of it |
|---|---|---|
| **Throttle** (RT) | An integrator: +120 u/s² along the nose up to 216 u/s (x1.5 at Time 10). Released, it sheds 120 u/s every second | Hold it. A lift costs speed, and winding back up takes 1.8 s. Every leg is longer than a wind-up from rest (194 u), so a lift costs time, never the next ring |
| **Drift** (LT) | Decouples the course from the nose and keeps 100% of the speed | Hairpins (90-150°) are far tighter than the ~87 u full-throttle circle. You either lift or drift |
| **Juke** (right stick to the rim) | A ~40 u sideways hop (80 u/s for 0.5 s), uncooled | A mouth twisted off your line is a juke, not a correction. The tightest mouth (22 u) is wider than half a juke, so one juke always puts you in it |

## The circuits (`ScarabRallyCircuit`, asserted by `ScarabRallyRoadTests`)

Each circuit is a closed polygon with its corners rounded to the rung's corner radius, a pure function of the
intensity and the shell (480-1080 u in the scene when the cell has no nucleus to size the inside), with no seed: every peer builds the same lap, and the race is the
same race each time, which is what a time to beat needs. Measured in the scene's shell
(`bash Tools/Build/scarab_rally_road_harness/run.sh --report`):

| | I1: beginner | I2: experienced | I3: pro | I4: legendary |
|---|---|---|---|---|
| Shape | a flat circle, 819 u out | a five-cornered loop, tilted 15 degrees, rising and falling | a three-lobe star, tilted, lifting 90 u | a five-lobe star with kinks, lifting 150 u |
| Rings a lap x laps = race | 8 x 3 = 24 | 10 x 3 = 30 | 14 x 2 = 28 | 13 x 2 = 26 |
| Lap length | 5,147 u | 5,346 u | 5,047 u | 6,154 u |
| Mouth radius | 64 | 46 | 32 | 22 |
| Road half width | 84 | 64 | 50 | 40 (one juke) |
| Tightest corner | 816 u (the circle) | 171 u: hold the throttle and steer | 96 u: just outside the full-throttle circle (87 u since the 2026-12-29 tune; drawn against 102) | 71 u: inside it, lift or drift |
| Juke-wall pairs a lap | 0 | 2, 264 u apart, plain | 4, 144 u apart, every third bar live | 6, 120 u apart, all live |
| Road prisms | 478 | 826 | 818 | 1,258 |
| Scenery prisms (pieces), after merging Ys-work | 198 (7) | 624 (20) | 1,155 (32) | 808 (22) + 654 of ruins |

Ring 0 stands where the road has run straight for 280 u, so the start grid (220 u behind it) is on the road. The
laps come from `RaceCourseSource.LapsPerRace`, the platform's own lap count (Thresher Time's pattern).

**Blast Run is gone from every rung** (`ScarabRallyCourse.LaysBlastRun` is false). I4 had kept Switchback's block
field; the juke walls are the Scarab's own obstacle and replace it. `ScarabRallyCourse.ForIntensity` (the open walk)
is still compiled, for the ruins tests, `SwitchbackBlastRunTests`, the sight-line audit and the card-art recipe.

## The road (`ScarabRallyRoad`)

A Scarab does not skim. It carries momentum, slides and hops sideways, so the road is open above and below and each
part stands where one verb is asked for:

| Part | What it is | Colour | The verb |
|---|---|---|---|
| Kerb studs | a pair every 36 u down both edges, shielded so the road outlasts the race | Blue | the width you have to slide in |
| Chevrons | two arms on the floor (0.55 of the half width under the centre line) pointing the way, every 96 u, twice as often in a bend; none within 30 u of a ring | Jade, Ruby, Gold, changing at each ring | the throttle: read the next leg from a distance |
| Berms | a banked wall round the OUTSIDE of every corner tighter than 320 u, 4 / 5 / 6 rows high | Blue | the drift: where a wide line ends up |
| Juke walls | a pair of slabs, the first across one half of the road, the second across the other, a short run later | Blue; live bars are danger prisms | the juke |

**The juke walls.** A slab reaches from the kerb to the centre line at I2 (steer, or juke) and 6 / 8 u past it at
I3 / I4, so no straight line passes both slabs: the second one is a juke (40 u) from the open half of the first. At
216 u/s the gaps are 1.2 s, 0.67 s and 0.55 s; the juke takes 0.5 s. No wall stands within 90 u of a ring, in a
bend, or between 440 u before and 150 u after the start line. The pairs are spread round the lap and alternate
which side closes first.

## The scenery (`ScarabRallyScenery`)

Yash is happy with Skim Race's layouts per intensity, so the scenery is Skim Race's own generator
(`SkimRaceSetPieces.Lay`) run on this lap, with three changes. Only the sculptures and landmarks are kept (clusters,
jellyfish, fish schools, coral fans, shells): the arches, canopies, tunnels, vines and slaloms are made to straddle
a ribbon, and here the road and its walls do that job. Each piece is moved out past the kerb (40 / 22 / 14 / 10 u
beyond it) and dropped if it still reaches the road, another piece or a standing ruin. Each piece's main colour
becomes Blue and its accent stays. Density is 0.2 / 0.8 / 1 / 1 of Skim Race's.

## The obstacles (I1-I3, 2026-12-29, beautifulb628)

Asked for as "add some objects to make the game more challenging". Taking Blast Run off I1-I3 (above) left those rungs with
rings and nothing else. `ScarabRallyObstacles` puts objects back without bringing the Dolphin's question back: nothing
stands ACROSS a leg, everything stands BESIDE it.

- **The straight line from ring to ring is always open**, a cylinder of the bigger mouth plus a margin (8 / 6 / 4 u), so the
  next ring stays in sight (Garrett's rule above) and a clean line touches nothing.
- **The stones stand on the side a wide corner swings out to.** Fly the leg tight, or drift it, and you pass inside them;
  carry too much speed through the ring and you meet them. That is the challenge, and it is the Scarab's own.
- **Three kinds, one a leg in turn:** arches (a broken ring round the line), fans (blades pointing at it) and slalom (posts
  on alternate sides).
- **Nothing** within 110 u of a ring, nothing in the first 340 u behind the first ring (the start), nothing in the nucleus.
- **Plain prisms with the game's own rules:** a hull breaks one and nothing grows back. Hitting one costs a Scarab a random
  roll; I3's danger prisms put the usual 4 s element debuff on it. Nothing moves, and nothing reads or writes a vessel.
- **Colours** are the ruins' own (`scarabRuinDomains`: Jade, Ruby, Gold, one a leg). `layObstacles` on the controller turns
  the lot off.

Measured headless on 100 courses a rung. "Wide line" is the share of legs where the curved, undrifted line from ring to
ring passes within 13 u of a stone:

| | Prisms a course (min-max) | Danger | Legs a wide line meets a stone on |
|---|---|---|---|
| I1 | 135 (127-138) | 0 | 1% |
| I2 | 286 (234-303) | 0 | 27% |
| I3 | 519 (479-532) | 59 | 62% |

So I1's obstacles are something to fly past, not a test: that rung teaches the throttle. The challenge starts at I2.
`ScarabRallyObstaclesTests` holds all of this and runs in `Tools/Build/scarab_rally_ruins_harness/run.sh`.

## The ruins (I4, 2026-11-24, Yash)

> **On the circuit (2026-12-29).** The ruins are still Spearline's, asked for round the circuit's 13 rings, with two
> changes. There is no block field to cut round (no rung lays Blast Run), and every ruin prism that reaches the road or
> the scenery's gap beside it is left out, then any ruin left under 24 prisms (`ScarabRallyScenery.KeepRuinsOffTheRoad`,
> tested). In the scene's shell that leaves 654 of 683 prisms. Colours are two Blue ruins to one tinted (Blue, Blue, Jade,
> Blue, Blue, Ruby, Blue, Blue, Gold). The text below describes the 2026-11-24 lay on the open walk; its field and
> sight-bore rules still hold in `ScarabRallyRuins` for a caller that passes a field.

Decoration: the garden ruins Spearline lays round its racing line at I4 (SPEARLINE.md section 2a), round this course's
rings. `ScarabRallyRuins` CALLS `SpearlineRuins.Lay` with the course's gates and adds no ruin of its own; it only
chooses which of Spearline's prisms this course lays. Plain prisms with the game's own rules: a hull breaks one, nothing
grows back, nothing reads or writes a vessel.

What Spearline's generator already holds here (tested on this course): a 60 u clear lane down each leg's flown line (the
I4 mouth is 22 u), nothing within 120 u of a ring, only on legs of 380 u or more, every prism at least 8 u thick, none
below I4.

What this course changes, and why:

- **Up to seven ruins, spread along the 24 rings.** Spearline's lap has seven legs; this chain has 23. Seven places
  are spread evenly along the legs long enough for a ruin, and each place takes the nearest leg whose ruin stands, so
  the prism count stays Spearline's and the ruins do not all stand in the first third of the race. A ruin is asked
  for only on those legs (Spearline is called with the course counted from that leg, the same rings and lanes),
  because Spearline's lane check on every raw prism is the cost. A ruin's kind follows its leg, so the
  seven are a mix of the kinds and a kind can repeat.
- **Cut clear of the block field.** Every I4 leg from the second ring on carries Switchback's block field. A ruin
  prism within 6 u of a field prism's bounding ball is left out, and a ruin with fewer than 24 prisms left is not laid.
  That takes about a fifth of each course's ruin prisms.
- **The next ring stays in sight** (Garrett's rule above). Spearline's lane follows the curved line a pilot flies; a
  wall across it could still stand in the straight line from one ring to the next. No ruin prism reaches into the
  sight bore the field itself keeps (34 u round the straight line at I4).
- **No turning wheel.** It never fits (a wheel needs 270 u clear of both rings, and the legs are 360-520 u), it would
  sweep the sight line, and its rim would pass through the block field. Where Spearline would lay a wheel this course
  gets a pergola. So nothing in the ruins moves and the race has no ruin tick.

Colours: one domain a ruin, Jade, Ruby, Gold in turn along the course (`scarabRuinDomains` on the controller; empty =
Blue). The block field is Blue and the next ring is lime, so the ruins read apart from both.

Measured headless on ten I4 courses (`bash Tools/Build/scarab_rally_ruins_harness/run.sh`, the shipped code and
`ScarabRallyRuinsTests`): 7 ruins on every course, 397-559 prisms (mean 467), 30-117 a ruin, beside a field of
2,600-3,400; choosing them takes about 150 ms a course, once, while the course is raised. The race lays the field out a
second time to cut the ruins round it (Switchback's layout is private to it). Compiled in Unity 6000.3.17f1 (batch mode,
2026-11-24, no `error CS`); not seen in Play (the hand test is in `Docs/UNITY_VERIFICATION_CHECKLIST.md`). `ScarabRallyRuinsTests` passes 13/13
in the open editor (34.6 s). Under the editor's Mono a lay is slower than on .NET 8: ten I4 courses with their ruins
and no field took 9.6 s in the tests, so choosing the ruins is about a second a course there, once, while the course
is raised (150 ms on .NET 8; a player build was not measured).

One race in the editor (2026-11-24, Play from Bootstrap, offline, I4, three Scarabs all flown by the Legendary AI,
normal speed, driven through the Pipeline): the course raised 480 ruin prisms from 1,835 candidates (Jade 245, Ruby
131, Gold 104) beside about 3,400 field prisms; the race ended after 139 s of game time at 62-78 fps; all 480 ruin
prisms still stood at the end (no pilot flew into one); the only console error in the run was a Cloud Code 404 the
offline boot logs. **Laying the ruins took 1.2 s on the live course** (0.9 s of it choosing them, before the field is
cut out), once, before Ready: a hitch a person may notice as the scene comes up. The stills showed ruins only far off,
so how they read up close is still a person's look.

The lay was then made to ask only the legs it keeps (it asked all 23 before). On the live I4 course in the editor it
went from 1.2 s to 0.84 s (one course each; 0.57 s of it choosing, before the field is cut). On the ten test courses
in the editor: 7 ruins on every course, 408-574 prisms (mean 479), 0.8 s a course to choose with the field, 0.17 s to
lay the field out again. `ScarabRallyRuinsTests` 13/13 in the editor after the change. What was left was Spearline's
own check of each prism against every leg's lane, three times dearer here than on its lap (24 legs, not 8).

That check was then made cheaper inside `SpearlineRuins` itself (Yash's go-ahead, 2026-11-24): the lay samples each
leg's flown line once (`LaneCache`) and passes over a leg whose whole line is out of reach, where it worked every
leg's curve out again for every prism. It lays the same prisms: old and new compared on 1,080 laps (Scarab Rally
courses cut to 24, 12 and 8 rings, three clear radii, two leg floors), 1,394,903 prisms, identical to the bit, in
2.3 s where the old code took 38 s. Every mode that calls the generator is the quicker for it. On this course in the
editor: choosing the ruins with the field 0.8 s to 0.09 s a course (the same ten courses, the same 7 ruins and
408-574 prisms), and laying them on the live I4 course 0.84 s to 0.33 s, of which about 0.17 s is laying the field
out again and the rest is making the prisms. All 24 ruins test classes were run in the editor after the change: 23
pass; Perch Run's `Every_dart_the_ai_plans_passes_the_standing_ruins` ran past its 180 s limit in its own loop (an
assert with a formatted message for every prism sample), which is that test's cost and not the generator's.

The I4 race was then run again with the new lay (2026-11-25, in the editor, three Legendary AI, offline, normal
speed, one race): 7 ruins of 415 prisms (Jade 162, Ruby 111, Gold 142), laid again on the live course in 0.27 s; the
race ended after 139 s of game time, the same as before the change; 59-78 fps while racing (one 15 fps sample as the
end screen came up); all 415 ruin prisms stood at the end; the only error in the console was the Cloud Code 404 the
first race also had. The AI's I4 times in the table below were measured
before the ruins; the ruins stand outside the lane the AI flies, but that was not raced again.

## What is reused, and what is new

- **Reused whole:** `SwitchbackController` (`ScarabRallyController` subclasses it and overrides the name, the course
  source, Blast Run and the crystal detour), the platform's laps (`RaceCourseSource.LapsPerRace`) and start grid, the
  Regatta AI steering (`AICommitFromApproachPoint`), `RaceGateTurnMonitor`, `GateRaceScoringRuleSO`,
  `RaceGateObjectiveProvider`, the race-beat toasts, Skim Race's set-piece generator and Spearline's ruins.
- **New (2026-12-29):**
  - `ScarabRallyCircuit`: the four laps. `ScarabRallyCourseSource` now answers them (rings a lap x laps).
  - `ScarabRallyRoad`: the road parts, the juke walls and the AI's wall dodge. `ScarabRallyScenery`: the scenery and
    the ruins' road keep-out. All three are pure, so every peer lays the same prisms from the rung and the shell.
  - `ScarabRallyController.OnCourseRaised` rebuilds the lap, checks the broadcast rings are that lap's (it lays no
    road beside rings that are not), and lays road, ruins and scenery with `PrismTrailBuilder.LayOne` under its own
    owner ids, released on despawn. All of it is laid in the scene's one `scarabRuinPrismPrefab`, so the scene did
    not change.
  - **Reused from the Skim Race session:** the pilot a game seats (`CallsignSetSO.objectiveSights`, read by
    `VesselPilotLoadout`), `NeedleSight` with `RaceGateRing.Live`, and the scenery paint (`SceneryLookSO`, `PrismLook`).
    This branch merges `claude/skim-race-env-colour-pilot` and adds only the `scarabSceneryLook` field.
- **From before:** `ScarabRallyCourse` (the Scarab's constants and the ring juke), `ScarabRallyRuins`.
- All the assets come from `Tools/Build/author_scarab_rally_assets.py` (on `hull_time_race.py`).

## AI

- The Scarab's AI holds full throttle (`ScarabVesselTransformer`: under autopilot the trigger reads as held) and
  can snap-dash. It does not drift, so it races the line at 216 u/s on a ~87 u circle.
- **It jukes (2026-11-07).** Each server frame the race projects every AI hull's line onto its next mouth's plane
  (`ScarabRallyCourse.JukeShove`). If the crossing is 0.6-1.4 s away (`aiJukeMinSeconds` / `aiJukeMaxSeconds`) and outside
  the mouth by no more than one juke (40 u, aiming `aiJukeMargin` 6 u inside the rim), it fires the hull's juke toward the
  mouth's centre through `ScarabJukeController.TryAutopilotDash`, the same committed dash a person's stick fires. Nothing
  about the vessel changed. **The drift is still owed:** the autopilot's drift is the Dolphin's commit loop in
  `AIPilot`, which Garrett's open #1786 (the nose lead) is changing, so a Scarab drift waits for it.
- **It jukes round the walls (2026-12-29).** Before the ring juke, each AI hull's line is projected onto every juke
  wall's plane (`ScarabRallyRoad.DodgeShove`). If it would meet a slab 0.3-0.9 s from now (`aiWallJukeMinSeconds` /
  `aiWallJukeMaxSeconds`) with `aiWallJukeMargin` 8 u to spare, it jukes toward the open half, through the same
  replicated dash. Tested on the laid walls; not raced.
- Its approach uses Switchback's numbers (commit 260, lead 300, through 220), all outside twice that circle.
- Nobody has raced it yet. The learning sweep picks up recorded races automatically (`AUTO_LEARNING.md`).

### AI: pace by difficulty (2026-11-17, elemental loop step 2)

Claude, on Garrett's "do your best on fun", pending his playtest. Raced in the real game (Amoebius headless, the
shipped AI alone, course seeds 1-3), the lower levels flew the nose rows that came before the Scarab's Legendary was
trained (1.8-3.5/s against Legendary's trained 15-18/s). So Medium, the rival a person meets by default, took 4x
Legendary's time (I3 199-254 s against 57) and never finished I4 in 420 s, and Easy never finished I4 either.
`aiScarabNoseFollowByIntensity` now gives Easy 3.5, Medium 5 and Hard 8 on every rung; Legendary keeps its trained row.

| Level | nose /s | I1 | I2 | I3 | I4 |
|---|---|---|---|---|---|
| Easy | 3.5 (was 1.8-2.1) | 85 | 102 | 108 | 189 (was DNF) |
| Medium | 5 (was 2.2-2.4) | 74 | 73 | 72 | 161 (was DNF) |
| Hard | 8 (was 2.8-3.5) | 66 | 64 | 64 | 144 |
| Legendary | 15 / 18 (unchanged) | 63 | 57 | 57 | 121 |

**These times are the open walk's (before 2026-12-29).** The circuits are longer (about 15,400 / 16,000 / 10,100 /
12,300 u a race) and have walls, so every row needs racing again; nothing below was re-measured.

Confirmed through the shipped code on fresh course seeds 4-6: Easy 74-85 s at I1 and 178-213 s at I4, Medium 69-75
s at I2 and 162-172 s at I4, every race finished. This changes the mode's AI, never the vessel (the LOCKED mode rule).

## What the circuits replaced on Ys-work (2026-12-30)

Two changes reached `Ys-work` the same day, from another session, and this branch merges them:

- **The quicker Scarab** (pitch and yaw 120 deg/s, acceleration 120 u/s2): the vessel's own, kept as it is. Its
  full-throttle circle is now about 87 u, not 102. The circuits were drawn against 102, so I3's tightest corner (96 u)
  can now be held at full throttle and only I4's (71 u) asks for a lift or a drift. The corner radii were NOT re-cut
  for it: that is a tuning decision to take after a flight.
- **Obstacles beside the line at I1-I3** (`ScarabRallyObstacles`: arches, fans and slalom posts on the open walk): NOT
  laid any more. They are placed against the open course's ring-to-ring line; on a circuit the road, the juke walls and
  the scenery stand where they would. The class and its tests are kept, unused, until its author and Yash decide
  whether to delete it or re-seat its shapes on the circuits (their login is not in `Docs/TEAM.json`, so no approvals entry
  could be queued: the merge commit names it).

## Known limitations

- The road, walls and scenery add volume to the shared race cell, which reads volume for its phase, and nothing raises
  the threshold; if a rung starts in Frenzy, that is why. They must also appear before the race can start (a laid
  prism waits on game time; `PauseSystem.BeginMatchLoad` refuses pauses during the load since 2026-12-29).
- Not run in the editor, and not flown. The stills made for the rework are wireframes of the laid prisms from the
  harness's dump, not the game's renderer.
- **The AI is steered ring to ring**, in straight lines. On a circuit that line cuts the inside of a corner, across
  the kerb studs (1.4 u studs 36 u apart, so mostly through the gaps). It has a wall juke and a ring juke and no
  drift, so I4's 71 u corners cost it speed. Its times are not measured on the circuits.
- **Cell life is not per intensity.** The scene keeps one cell config (Skim Race's race cell). Skim Race's flora and
  fauna per rung are tied to its baked ribbon and were not brought over.
- **The fauna corridor is an open chain** (`SwitchbackController.ApplyFaunaCorridor`, private): the closing leg of the
  lap, from the last ring back to the first, is not fenced.
- **Card art and the sight-line audit still draw the open walk** (`card_art_harness`, `sight_line_audit` call
  `ScarabRallyCourse.ForIntensity`). `/cardart` needs a recipe on `ScarabRallyCircuit` to show the circuit.
- The juke is not measured against an actual wall or ring entry. The 40 u figure is `jukeSpeed x jukeDurationSeconds`.
- Prism counts are not profiled: I4 lays about 2,700 prisms (road 1,258, scenery 808, ruins 654), under the
  Blast Run field it replaces (2,600-3,400 plus ruins).
