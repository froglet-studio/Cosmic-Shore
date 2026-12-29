# Game fixes: before/after footage (Gbox, night of 2026-12-17)

Code: worktree D:\CosmicShoreBuild\gapfix-wt moved to **4f0e177843** (origin/claude/project-thread-l245ht: regrowth from the
rim 8bb6821452 + Frenzy vessel rules 9c552c3dea). The local director edits were stashed and popped back with no conflict
(no file overlapped). Unity compiled it with **0 errors**. No game code was changed and nothing was committed or pushed.
"Before" is the same build with the new behaviour switched off at runtime (woundRadius 0 / a cell's frenzyVesselRules None).
New director verbs, local only: `ewound R`, `frules CELL RULES`, `efloor CELL PHASE|none`, `ecalm CELL|off`, `fwatch CELL [s]`
(phase changes + stats every s), `fstat CELL`, `waitphase CELL [!]PHASE TIMEOUT`.
All takes: escort eseed 12, d4, claim AI on, holder on, all seats AI, shields off, HUD off, Photic, game audio (FMOD NRT),
recorded at 1/60 s per frame, 1920x1080 raw -> 1280x720 60 fps clips. Logs: D:\FootageLoop\trailer-fix02\director.log.

## Videos (this folder)

| file | what | size |
|---|---|---|
| 01-take-the-cell-before-after.mp4 (14.6 s) | Fix 1. Left: fix01-before-turn-a (Scarab's core, the world never turns). Right: 6.5 s of fix01-after-turn-b-moment (fix 1: the cage flashes red as the world turns), then 8 s of fix01b-scarab-turn-a-moment (fix 1 v2: the flare in the squad's teal). | 10.8 MB |
| 02-regrowth-before-after.mp4 (45 s) | Fix 2, regrowth. 25 s full frame, then 20 s zoomed 2.4x on the bite. Same camera (`arkcam 380,200,40 40,60,30`, Ark frame), same 10-plate bite at the same spot, same moment (1 s into the take, Ark ~400 from Garland's core). | 23.9 MB |
| 02-frenzy-before-after.mp4 (50 s) | Frenzy vessel rules. 30 s wide orbit on Scarab's nucleus, then 20 s chase on the Squirrel. | 19.9 MB |

## Fix 2: Ark regrowth (D:\FootageLoop\clips-fix02)

| take | what it shows | rating |
|---|---|---|
| fix02-regrow-before (40 s) | woundRadius 0 (old order). The bite lands at 1 s (a dark pocket and a spray of shards, starboard midsection, left of the reactor orb). The reactor regrows 37 plates in the 40 s, **all near the reactor (ark-local z 52-182), none in the bite**: 9 of its 10 slots are still open at the end. | 2 |
| fix02-regrow-after (40 s) | woundRadius 30 (default). First plate 1 s after the bite; **the bite was down to 2 open slots after 7 s** (7 plates, one a second), from the edge in, then the reactor took two single holes elsewhere and came back for the last 2 (at +11 s and +16 s). Hull 709 -> 724/724 (full) in 16 s. At ~17 s an orange crystal-like block passes the lens for a moment. | 2-3 |

Numbers (director log, a line per regrown plate):
- Rate: **1.00 plate/s in both** (d4), as before.
- Where: BEFORE 0/10 bite plates in 40 s (37 plates went elsewhere). AFTER 10/10 in 16 s, all but 2 in the first 7 s.
- Rim first: the log's per-plate positions move steadily across the bite in AFTER; at this distance the eye reads "the dark pocket fills in"
  rather than a ring closing. The zoomed half of the video shows it best. It is still subtle: plates are the same blue as the hull, so a
  closed hole only reads as the dark gap going away.
- Core colour: Garland never left Calm/Restless during either take (no Frenzy, so no red), but the core is not in this frame.
- Not identical conditions: in the BEFORE run the Ark had **88 empty slots** from fauna bites by the time of the take, in the AFTER run only 7.
  With the old order those other holes were nearer the reactor, which is exactly why the bite never got a plate; with the new order the bite was
  the densest wound. I staged `ecalm` on the Ark's cell in the BEFORE run as insurance against a Frenzy; Garland never reached Frenzy, so it
  never acted (no phase override logged).

Observation: Garland is never in Frenzy during the Ark's heal any more (largest domain ~550-610k against a 2.53M Frenzy line). It did go
to Frenzy later (t 440 in one run, t 856 in another) at that same ~590k volume, so that Frenzy is not the volume rung; see the bug notes.

## Frenzy vessel rules (D:\FootageLoop\clips-fix02-frenzy)

Setup: squad **Squirrel, Sparrow, Rhino**; the Frenzy came on its own in **Scarab** (Garland no longer reaches Frenzy while the squad is there).
BEFORE: every cell `frenzyVesselRules = None`. AFTER: `All` (default). I held Scarab at Frenzy with a phase floor while filming (so both
takes show a Frenzy for the full 60 s), then released the floor and timed the lift. That floor turned out to hide AFTER's natural lift time (below).

| take | what it shows | rating |
|---|---|---|
| fz-before-wide (40 s) | `orbit` on Scarab's nucleus from 1150. Faint red Frenzy cage, the Ark sails in, the squad's blue trails pour across the whole frame and keep thickening. | 2 |
| fz-after-wide (40 s) | Same orbit. Same red cage and Ark, visibly fewer new trails: the existing trail lines hang there, nothing new streams in behind the vessels. | 2 |
| fz-before-squirrel (20 s) | Chase on the Squirrel: big glowing blue trail bars stream off it and around it. | 2-3 |
| fz-after-squirrel (20 s) | Same chase: the Squirrel flies **with no trail at all**; only older trails and Sparrow tracer beams around it. The clearest difference of the night. | 3 |

Measured (director `fwatch`/`fstat` every 1 s; Scarab, game seconds from the Frenzy start):

| | BEFORE (None) | AFTER (All) |
|---|---|---|
| Frenzy came on | t 537.8 (5963 prisms, vol 58k) | t 950.0 (5860 prisms, vol 56k) |
| prisms in the cell +30 s / +60 s / +90 s | 9645 / 11298 / 13710 | 6045 / 5705 / 5439 |
| cell volume +60 s | 206k (rising, 256k at +150 s) | 106k (falling) |
| trail held (`FrenzyHoldsTrail`) | never | all 3 vessels, every sample inside a Frenzy cell |
| Rhino trail length over the Frenzy | 14940 -> 21017 (growing) | 11897 -> 11653 (flat, oldest segments ageing out) |
| Squirrel steals (RoundStats.PrismStolen) | 9 -> 34 during the run | stays 4 in the Frenzy; "hostile destroyed" 0 -> 5 instead |
| Frenzy lifted | **never**: still Frenzy 200 s after it began (timeout), 108 s after the floor came off | **at once when the floor came off (t 1051.5, 101.5 s after it began)**: the cell was already below the line |
| Garland's Frenzy (same runs) | began t 440, still on at t 738 (>= 298 s; rules were All for its first ~80 s, then None) | began t 856.5, lifted t 1019.6 (**163 s**) |

So in these paired runs the Frenzy came down in AFTER and not in BEFORE, and the squad's prism count fell instead of more than doubling. But see the third datapoint below: with the squad gone, a Frenzy can stay on under the new rules too.
- Trails stop in the Frenzy: yes (and on camera: the Squirrel and Rhino chases show no trail). Come back when it lifts: the vessels showed `hold 0` again once outside a Frenzy cell; I did not catch a
  vessel inside Scarab at the instant it lifted (the reel take below tries).
- Squirrel steals destroy: yes by the counters (no new steals in the Frenzy, destroyed count up), but only ~5 in 60 s, not visible on camera.
- Sparrow rounds and blasts on the squad's own prisms: **not proven**. The friendly-destroyed counter rises in BEFORE too (Sparrow 148 -> 187,
  Rhino 18257 -> 34447 with rules off), so `FriendlyPrismsDestroyed` counts something else as well (see bugs). No camera shot shows it.
- Allied ships never hit: not measured (no hull-hit counter in the director); no vessel died in either run.
- Console: no gameplay exceptions in the whole session. Only editor noise (SearchDatabase index ArgumentOutOfRange at boot, Vivox 403 and
  Cloud Save errors because the director runs offline, licensing chatter).

## Possible bugs / design notes (not changed, not committed)
1. **Frenzy is not tripping on volume.** Scarab went Frenzy at vol 57k against a 391k Frenzy line, both runs, each time at ~5900 prisms;
   Garland went Frenzy at ~590k against 2.53M. Looks like the prism-count perf backstop in `CellPhaseRules.Compute` (LiveBlockCount) is what trips
   escort worlds, so squad trail SEGMENTS, not mass, set the Frenzy. That also explains why AFTER lifts so fast (the count drops under the line as
   old trail ages out). Worth checking the backstop's number for escort worlds.
2. `RoundStats.FriendlyPrismsDestroyed` climbs with Frenzy rules off and outside a Frenzy (Rhino 535 by Garland's entry, 34k by the end), so it
   cannot show the new friendly-fire rule. Probably the Rhino's own trail/blades on its own prisms (or own-trail ageing credited as a kill).
3. Regrowth leaves the last 2 slots of a wound for later: after 8 of 10, the reactor filled two singleton holes elsewhere before finishing the
   bite. Probably the two leftovers are > woundRadius 30 apart, so each counts as a wound of 1 and ties with any other single hole.
4. The squad hull counts as Jade cell volume: the jump of +100k in Scarab ~20 s into BEFORE (+37k in AFTER) is the Ark arriving, not trails.
5. The 9c552c3dea commit removed the escort's calm cap, so a taken world can again stop the heal. Tonight it did not matter for Garland (it stayed
   Calm/Restless while the Ark healed), but Scarab was in Frenzy whenever the Ark was there.

## A third Frenzy datapoint (the reel run, rules All, no floor)
In the reel run Scarab went to Frenzy at t 1436.8 (6091 prisms) and **did not lift**: still Frenzy at t 1596 (160 s), when my 4-minute
wait ran out. The squad left with the Ark at ~t 1500. After that the prism count stayed at ~5800-6130 and Jade volume rose
again (150k -> 166k) with no vessel inside. Something keeps adding Jade prisms after the squad leaves, so the count hovers on the
Frenzy line. My guess (not checked): the creatures that hatch in the claimant's colour (fix01b) and their mass. So the new rules
work while the squad stays and fights in the Frenzy; a world the squad sails away from can stay in Frenzy.
Garland's Frenzy (rules All) lifted after 163 s, 137 s and (run 3) later than my window; it always began ~100-115 s after
its previous phase change, at the same ~580k volume, which looks like a timer or the containment rule, not mass.

## Voyage reel takes under the new rules (D:\FootageLoop\clips-e021; game audio on, shields off, HUD off, Photic)

| take | what it shows | rating |
|---|---|---|
| e021-heal-close (25 s) | Garland, `arkcam 330,140,-30 80,40,0` fov 34: the starboard midsection with the reactor orb. A 12-plate bite at 1.5 s; it regrows at 1 plate/s and the hull is full again at ~11 s (log: 10 plates, t 1159.9-1168.9). The hull is big and clean in frame, but the bite only reads as a darker patch; you need to know where to look. | 2 |
| e021-heal-wide (22 s) | Wider `arkcam 420,260,120 40,40,0`, bite at the aft midsection. Garland had just gone to Frenzy (red cage around), so **no plate regrew**: the honest "a Frenzy stops the heal" shot. | 2 |
| e021-heal-wide-b (22 s) | Same wide camera, earlier in Garland (14-plate bite, 50+ holes from fauna). The reactor alternates between the bite and a bigger wound at the stern (4 plates in the bite, 5 at the stern), then Garland's Frenzy at t 1732.6 stops it. | 1-2 |
| e021-frenzy-rhino (20 s) | Chase 70 back on the Rhino in Scarab's Frenzy: the Rhino flies with **no trail**; tracer lines and old trails around it. Clean, readable hull. | 2-3 |
| e021-frenzy-orbit (25 s) | `orbit` 800 on Scarab's nucleus in Frenzy: faint red cage with the Ark coming down into it; at ~17-20 s the cage **flares teal** (the squad takes the world, fix 1 v2) for ~3 s, then back to red. Best moment of the night for the reel. | 3 (moment) |
| e021-frenzy-lifted (15 s) | Meant to show the Frenzy lifting, but it never lifted (above), so this is Scarab still in Frenzy after the squad left. | 1 |

Housekeeping: my Unity (gapfix-wt) quit through the inbox `quit` at 04:29 ET; Garrett's editor was never touched. Cosmic Shore editor
prefs: my runs changed 8 values (session ids, daily-challenge dates, SettingsModifiedUtc, LaunchFlags); I put back exactly those 8 from
D:\FootageLoop\clips-fix02\cosmicshore-editor-prefs-before.reg, and the final export matches the backup line for line (voyage.state was
never changed: no escort berthed). AskEveryPlay set back to 1. ColorSet blueringedoctopus, OfflinePreferred 0.
Scripts: C:\Claude\footage-loop\scripts-fix02 (sbs.sh makes the side-by-sides). Director edits stay local and uncommitted in
D:\CosmicShoreBuild\gapfix-wt (detached at 4f0e177843).
