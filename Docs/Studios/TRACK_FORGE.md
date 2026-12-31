# Track Forge

The tool that makes the tracks of the Time games. One page, six vessels, four intensities.

- **Live page:** https://claude.ai/artifact/RB57xU3Sf8nGHkaTe8xp7R (private to Yash until he shares it)
- **Source:** `Docs/Studios/TrackForge/` (`index.html` the page, `track.js` the generator, `check.cjs` its checks)
- **Asked for by:** Yash, 2026-12-30, after his talk with Garrett about the Time-game tracks
- **Status:** round 1. The tool is built. No track is confirmed yet. Scarab Rally can race Track Forge laps since
  2026-12-30 (authored from the default Scarab recipe, switch off; `SCARABRALLY.md` "The Track Forge laps"); the
  other five games are not built.

## What was asked

Garrett: take the tracks from real racing circuits, but make them three-dimensional. No rotational or translational
symmetry, never planar, different heights, twists and turns. With rising intensity the turns get harder and speed is
needed more. A parametric equation with one time parameter defines the turns and curves.

Yash: build an artifact tool first, with a few general parameters, plain text and random options, that makes a track
for the Time game of each of his six vessels. It has to carry what the Time games do today (switches, positions,
additions, environment objects). Each vessel's track is its own, from how that vessel flies. Keep the old track work
and bend it to the new goal. Confirm a track in the tool, then build it in the game in a later session.

## The six

| Vessel | Time game | What the tool gives it by default (lab) |
|---|---|---|
| Squirrel | Skim Race | Figure of eight (after Suzuka), a barrel roll and a corkscrew, strong twist: one ribbon to skim |
| Stoat | Slingshot | Long straights (after Monza), two hairpins to swing round, a wide lap for its wide corner floor |
| Dolphin | Switchback | Corkscrew hill (after Laguna Seca), two windings, switchbacks, a dive and a hairpin, open ended |
| Manta | Redline | Fast sweepers (after Spa), a loop and a dive, the tallest track |
| Scarab | Scarab Rally | Tight streets (after Monaco), hairpin, chicane, switchbacks, corners down to 64 u |
| Grizzly | Grizzly Time | Today's own ring with its shipped corner angles, a climb and a dive |

## How a track is made

A track is one closed curve `P(t)`, `t` from 0 to 1 once round the lap:

`P(t) = R · Tilt( Lift( B(w·t) + c(t)·n(t) ) · e(t) )`

- `B` is a base outline: eight hand-drawn plan views after real circuits (Monza, Spa, Suzuka, Monaco, Laguna Seca,
  Mount Panorama, Interlagos, Silverstone), the game's own unused generator (`SpawnableRaceTrack.cs`: an ellipse with
  seeded harmonics), today's gate ring (`HeadlongCircuit` with the game's shipped corner angles), or a seeded knot.
  This is where the old track work lives on: two of the bases are the game's own generators.
- `w` is the number of windings round the cell, `c(t)` six seeded sines across the line, `e(t)` an egg, an oval and a
  three-cornered term at unrelated phases, `Lift` seven seeded sines of latitude on the cell's shell, `Tilt` a seeded
  lean of the whole loop.
- Then every corner tighter than the vessel's floor is rounded off, the pieces (chicane, hairpin, switchbacks,
  corkscrew, loop, climb, dive, barrel roll) are added in the track's own frame, the track is kept inside the cell's
  shell, and strands that come too close are pushed apart.
- The Equation tab shows this with the recipe's numbers, and the finished line as one sum of sines (12 harmonics).

**One recipe makes all four intensities.** The ladder (lab) scales the recipe: I1 60% of the corners, 75% of the
height, 45% of the twist, 60% of the piece size and a par at 60% of the vessel's flat-out pace; I4 120%, 112%, 125%,
115% and 94%. The corner floor comes from the game per intensity and never widens as intensity rises.
The floor is held at two scales: over 0.3 of the floor (a corner) and over a 48 u piece (a ripple; lab, the span of
a Scarab Rally road piece). The short measure carries about a tenth of noise, so its check asks for 0.8 of the floor.
Before 2026-12-30 only the long scale was held and a default line rippled down to 40% of its floor over 48 u.

**Lap length, straight road, start straight (2026-12-30).** Three rules a recipe can ask for, on by default for the
Scarab only; the other five default tracks are point for point what they were.

- *Lap length* holds the lap within 15% of today's, so the race takes as long on the same lap counts.
- *Straight road* asks for runs the game can dress. At 50% the Scarab gets the juke-wall runs its game uses (0, 2, 4,
  6 for I1 to I4), long enough and far enough from the rings for the game's own wall rule. Rings stay off them.
- *Start straight*: a game that states one (Scarab Rally: 280 u behind the first ring) always gets it.

A track with any of them is solved as a rope of fixed length that keeps the corner floor, the runs, the shell and the
gap between strands. The solve can fail: it tries up to eight times, calming the small wriggle, keeps the try with the
fewest broken rules, and the page shows what is still broken. **For the Scarab about one seed in five passes every
rule at all four intensities** (4 of 20 scanned, mostly I1, whose 260 u floor is widest), so after New seed read the
checks. Seeds seen to pass: 1593 (the default), 1630, 2111, 2185. On the other vessels the two settings are a trial:
most of their tracks then break a corner floor.

**Not symmetric, and measured.** The track is laid over itself turned, flown backward and mirrored, each time at the
best fit; the miss, as a share of the track's own radius, has to be 15% or more. A circle, an ellipse, a trefoil, a
mirror-only egg and an 8-fold ring all score 0 (`check.cjs`). A track under 15% is rebuilt more lopsided, up to four
times. Today's Scarab Rally circuits, Redline's I4 triangle and Skim Race's dumbbell would all fail this.

## What the page does

- **Track:** describe it in plain words ("long and fast like Spa with a loop and a dive, very tall, no ruins"), or
  Randomize, or the vessel default. Then a base outline, a seed, windings, open or closed, lap length (free
  or today's), and six dials: size, corners, tightness, straight road, height, twist.
- **Pieces:** signature sections at a point of the lap.
- **Objects:** every layer the game lays today (gates, ring crystals, hoops, doors and keys, block fields, movers,
  moons, belts, kegs, chalk, walls, berms, scenery, ruins, plants, creatures), each with a switch and an amount,
  placed by the game's own rule on the new track. Any object can also be added by hand at a point of the lap.
- **Equation:** the curve, its harmonics, and the recipe as one line of text to copy or paste.
- **Confirm:** the checks, the Confirm button per vessel, and the export.
- The stage is a 3D view (orbit, ride, top, side; coloured by the speed the vessel can hold, or by height). The strip
  under it is one lap: turns, climbs, speed, and where everything sits. The table beside it is the four intensities.

## What comes from the game and what is lab

Every number in `track.js` under `VESSELS`, `GAMES` and `LAYERS` names the file it was read from (Ys-work,
2026-12-30). Lab-proposed, and labelled so in the code and on the page: the ladder, the default recipe of each vessel,
the corner floors of Skim Race, Switchback and Scarab Rally I1 (those games state none), the Skim Race shell, the
Scarab's cruise speed, the plant and creature layers outside Skim Race, the par-time rule, the 15% asymmetry bar.

## Checks run

- `node Docs/Studios/TrackForge/check.cjs`: 454 checks pass. Same recipe gives the same track; all 24 default tracks
  (6 vessels x 4 intensities) are unlike themselves, leave their plane, hold the corner floor, stay inside the shell
  and keep strands apart; floors never widen and pace rises with intensity; symmetric control shapes score 0; the
  recipe line round-trips; the Scarab's lap length, straight runs, start straight and juke-wall pairs (by the game's own
  rule, through the lap exporter); the word parser; 120 dialled recipes do not crash; the export's shape.
- `node .claude/skills/labmaker/verify_lab.cjs Docs/Studios/TrackForge/index.html`: PASS (no console error, fits the
  window, no sideways scroll on a phone, deterministic batch, stage not blank).
- A browser run of every control (words, Randomize, add a piece, add an object, switch a layer, Confirm, Ride): no
  error.
- **Not run:** nothing in Unity. No C# changed. No track has been flown.

About a quarter of recipes dialled to extremes fail one of the page's checks (too regular, or a corner under the floor).
The page shows the failing check in red; such a recipe is confirmed with its failing intensities listed.

## What this does not model

It does not fly the vessel: par times come from the turn rate and a simple speed-up rule. Abilities (drift, sling,
burst, soar, juke, bomb jump) are not simulated. Objects are marks at the right place and size, and nothing collides.
Whether a track is fun is judged in the game.

## Building a confirmed track in the game (the next sessions)

A confirmation is saved in the artifact's store as `tracks/<vessel>` (the recipe, its one-line form, a summary per
intensity). `TrackForge.exportSpec(recipe)` gives schema `trackforge/1`: `centerline` (position, up, bend radius every
third sample), `stations` (position, axis, mouth radius), `objects`, `ribbon`, `stats`, in Unity units with the cell's
centre at the origin and Unity's left-handed axes.

| Game | What takes the export today | Smallest way in |
|---|---|---|
| Skim Race | `SpawnableWaypointTrack` (`waypoints[i].positions`, `waypointUps`, `crystalsPerLap`) | Author the four waypoint lists from `centerline`; the anchors from `stations` |
| Scarab Rally | `ScarabRallyLap` (`Points`, `Tangents`, `Ups`, `Sides`, `Radius`, `RingSamples`) | Fill a lap from `centerline` in place of `ScarabRallyCircuit.Build`; road, walls, berms and scenery already read the lap |
| Slingshot, Redline, Grizzly Time | `RaceCourseSource.Build` returning `List<RaceGate>` | A course source that returns gates from `stations`; the dressing that assumes straight legs of 380 u or more needs a look |
| Switchback | `SwitchbackCourse.Generate` (gates) and `SwitchbackFeatureLayout` | Gates from `stations`; doors, keys, blocks and movers through `SetLayout` |

**Scarab Rally is built this way (2026-12-30)** and is the pattern for the others: the recipe line in
`Tools/Build/track_forge/scarab_rally_recipe.json`, a generator with a `--check` gate
(`Tools/Build/author_scarab_rally_track_forge_assets.py`, which runs `track.js` in Node through
`Tools/Build/track_forge/export_scarab_laps.cjs`), the laps as numbers in `ScarabRallyTrackForgeData.cs`, and a
serialized switch on the controller whose default is whether the recipe was confirmed. To build a confirmed Scarab
track: `python3 Tools/Build/author_scarab_rally_track_forge_assets.py --line "<the line from the tool>" --confirmed`.

Each of these is its own session, one vessel at a time, after Yash confirms that vessel's track in the tool. Each
changes a game other people's work sits on (Scarab Rally's circuits are from 2026-12-29), so each starts with
`who_works_where.py` and ends with the verify rule.

## Open questions for Yash and Garrett

1. Is "a parametric equation with a time parameter" read right as one closed curve `P(t)`? The tool also gives the
   finished line as a sum of sines.
2. Laps. The Scarab's lap is now held to today's length. The other five are still longer than today's rings, with the
   same lap counts. Hold those too?
3. Redline ships a wider corner floor at I2 (205 u) than at I1 (178 u). The tool never widens the floor with
   intensity. Is that right for Redline?
4. Slingshot, Redline, Grizzly Time and Switchback have no ribbon: a gate chain only shows a 3D track through where
   its gates stand. Should any of them get a visible line?
