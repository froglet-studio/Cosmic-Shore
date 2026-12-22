# AI learning: what the last races taught

Written by `Tools/Build/ai_learn.py --run` (the scheduled AI learning sweep, `Docs/AI_SYSTEM/AUTO_LEARNING.md`) on 2026-12-22 22:31 UTC. Nobody runs it by hand: every race flown in Unity reaches it on its own.

**2 new flight(s)** since the last learn.

## Joust

New flights: Squirrel 1.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Squirrel | I1 | 2 | 0 | - | - | 2026-11-25 20:24 |
| Squirrel | I2 | 1 | 0 | - | - | 2026-12-22 00:21 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Riposte

New flights: Swordfish 1.

- **Swordfish: measured, not written** - no measure for RampBoostAIPolicySO yet (its policy SwordfishAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Swordfish | I1 | 1 | 0 | - | - | 2026-12-22 00:37 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Files the learners changed

- `Docs/AI_SYSTEM/LEARNED_DRIVES_Joust.md`

## What the sweep judged (2026-12-23)

2 new flights, both from the `owner` ledger, flown 2026-12-22 on a `bleeding-edge` build (`064af1c440`). That commit is
not on GitHub, so whether the build has the AIs' last change could not be checked. No policy asset changed, so there was
no number to keep or drop, and neither AI is judged:
- **Joust (Squirrel, I2, Legendary seats):** left after 114 s with no result. The stick was still in 90% of the samples
  and the Squirrel flew straight out to 3220 u from the centre, so this was not a fought match. The two AI Squirrels
  moved the whole time (109 and 92 u/s, never stopped) and followed to about 2800 u. **The learner still counted it as
  finished**, which brings Joust to the 3 it needs; it wrote nothing only because there were too few boost ring moments.
  Fixed the same day: see the first item below.
- **Riposte (Swordfish, I1, Medium seats, report only):** left after 29 s with no result, too short to judge. Both AI
  Swordfish kept moving (91 and 75 u/s) and used the ramp.
- `promote_trained_drives.py --check`: OK. `learn_drives_from_flights --mode Joust --check`: OK.

## Waiting on

- **The learner counted abandoned matches as finished** (found and closed 2026-12-23, on Yash's word): `completed()` in
  `learn_drives_from_flights.py` counted any match without rings left after 60 s or more. It now does so only for the
  old recorder's wording ("race left before the finish", last written 2026-10-25); the fixed recorder's "left before the
  end" means the person quit and never counts. That drops 40 flights in 17 modes (Broadside 8, Jackstraw 8, Brood Rush
  3, Joust 3, the rest 1 or 2 each). Every mode with a learned record was compared under both rules and the 10 whose
  counts changed were relearned: **no AI number moved**. Joust is back to 1 finished race. Brood Rush proposed its held
  Dolphin, Manta and Rhino numbers again, as it did under the old rule; dropped again (the arena-game item below). The
  person table's 0 finished in Friction, Corona, Scurry and Landslide is a separate fault and stays open below.
- **The Skim Race learner learns from races the AI won** (2026-12-12): `learn_from_flights.py` `done_of` counts a Skim
  Race as finished when it ended "race over", so the race the AI won in 47.7 s (person 10 crystals left) is now one of
  the "fastest 3 finished" it measures. It is report only, so no policy moved; the fix is to require the person's own
  result row to have finished (Yash's learner). Same family as the "finished" mismatch item below.
- **Brood Rush and Broadside are arena games the learner writes into** (2026-11-23, Yash's call on `ai_learn.py`,
  Garrett's on the plan): add them to `HOLD` beside Regatta, or say the committed `DolphinAIBoostPolicy_BroodRush`
  variant stays. Until then the sweep keeps no new Brood Rush or Broadside numbers (2026-11-25: a full relearn proposed Dolphin
  `stickBand` 0.291 -> 0.909, `engageRunwaySeconds` 1.795 -> 0.659, and a first `MantaSoarAITuning_BroodRush`; both
  dropped; 2026-12-01: the same Dolphin numbers and a first `MantaSoarAITuning_BroodRush` (`BoostStickBand` 0.025,
  `YawsteryStickBand` 0.425) proposed again from one new Manta race, both dropped again).
- **The Manta learner writes a Soar band the AI cannot fly** (`BoostStickBand` 0.025 in Bloomrush, proposed again for
  Brood Rush, 2026-11-23): the person's band is measured on the person's stick, and the AI's stick is never that
  still. This is most likely why **Bloomrush's Manta AI never soars** (0.00 of 545 samples, 76 vs 6074 volume at I1,
  2026-11-20; again 0.00 of 576 samples on 2026-11-26): diagnose with `/vessel-ai` in the Manta's Soar autopilot and the learner's Manta measure together;
  whoever owns the Manta AI.
- **Corona's Manta AI does not finish** (9 blooms left at Medium I1 when the person finished in 472 s, 2026-11-21, one
  match): look at it together with the Bloomrush item; more matches before anything is written.
- **Brood Rush's AI seats took 0 broods in both matches with a result** (2026-11-23, Medium and Legendary, I2): two
  matches, so watch; if it holds, it is a `massspace-arena` balance finding for Garrett, not a number to learn.
- **The Shrike, the Meerkat, the Goby and the Honeyguide carry a borrowed boost policy that cannot act** (2026-11-22; the Goby's `SquirrelAIBoostPolicy` in Perch Run added 2026-11-24; the Honeyguide's `SparrowAIBoostPolicy` in Slip Line, 2026-12-02): the Shrike's
  `SparrowAIBoostPolicy` presses `BoostActionSO` and the Meerkat's `StoatAIBoostPolicy` presses `SquirrelTubeActionSO`,
  and neither hull binds that action. Their AIs race on their trained controllers (the Shrike won Thornline), so this
  is a missing piece, not a broken race; whoever owns those hulls in the elemental loop gives each its own policy
  (or none) before a learner can measure it.
- **Skim Race rival ring progress is not recorded** (0 rings, 0 of 70 finished, while the person won 1 of 16 matches with a result, 2026-12-02): same recorder fix as below. Spearline's Swordfish rivals read the same way (index 0 stalls in 15 races while they finish or end 2-3 gates short, 2026-12-01).
- **Rival velocity is not recorded for the Jacks and the Shrike** (0 u/s in every sample, 2026-11-22), so the rival
  report calls a winning AI stuck; a recorder fix in a normal session.
- **Headlong's Rhino AI (Garrett, the AI plan's promoted drive):** 4 of 40 rings in 146 s at Legendary I4 in the real
  game (2026-11-13); diagnose in the real game before the next round grows from this genome.
- **Hood and Jackstraw's AIs (Shombith):** report only while their controllers steer the AI.
- **Trained drives against races (Garrett, the AI plan):** when a promoted variant should learn from people again.
- The Breakwater rocket max range (about 679 u, past its 229 u reach) waits on whoever owns the Breakwater rocket.
- **Perch Run's Goby rivals read 65% stuck at 0 u/s** (13 races, 2026-11-25; 12% on 2026-11-24): the 0 u/s says
  rival velocity is not recorded for the Goby either, so add the Goby to the recorder item above before judging it
  stuck. They finished 8 of 13 and the person won 4 of 9 at I1.
- **No measure for `RampBoostAIPolicySO` yet:** Swordfish (Brood Rush 5, Spearline 6 races waiting) and Jacks (Decoy
  Run 1, Trawl 3).
- **Switchback's Dolphin AI stalls at ring 0** (132 stalls at index 0 over 139 rival races, 28 finished, 2026-11-26; 134 of 142, 29 finished, 2026-11-27):
  look at the start leg with `/vessel-ai` before more numbers are written; whoever owns the Dolphin AI in Switchback.
- **To build:** a Tiger Moth learner (Tapestry, Waystation, Dustup, Sirocco; 3 more races 2026-12-02), a recorder check for Waystation's results table (yskha's 2026-12-03 race repeats belac's), a Jewel Wasp learner (Gorge 2, Marionette 1) and a
  Brittle Star measure (`BrittleStarSpeedModeAIPolicySO`, Flatline 4 races waiting).

- **Meerkat, Warpline I4 (2026-12-03):** 0 of 4 finished, rivals 3 of 8; waits on the Meerkat policy item above.
- **Breach's Orca carries `SparrowAIBoostPolicy`, which presses `BoostActionSO` the Orca does not bind** (2026-12-04, 2 races): the same missing piece as the Shrike/Meerkat/Goby/Honeyguide item above; the Orca's rivals still finished 2 of 6 at 19.5 rings/min.
- **No rival rows recorded in Friction, Hedgerow, Scurry, Salvo or Jackstraw** (2026-12-04): these modes' AI seats leave no rival samples, so the learner sees only the person; add them to the recorder item above.
- **Grizzly Time waits on jtgjones's `grizzly-v3` bomb-trigger rework** (15 unmerged commits, 2026-12-04): learn the Grizzly once it lands; its rivals finish 7 of 31 at 4.5 rings/min with most stalls at index 0-1.
- **2026-12-05:** Ice Shelf's Orca joins the Breach item (same `SparrowAIBoostPolicy`, 1 race); Den Builder (1) and
  Snap (2) join the Goby item; Gorge adds 1 Jewel Wasp race and Dustup 1 Tiger Moth race to To build.
- **2026-12-08:** Pod Hunt's Orca (2 races) joins the Breach item; Undertow's Scarab (10 races, no rival rows) joins
  the no-rival-rows item; Dustup 1 and Tapestry 2 Tiger Moth races join To build; an Angler measure
  (`AnglerLeapfrogAIPolicySO`, Glasshouse 2, Kelpwood 2 races waiting) joins To build.
- **2026-12-09:** Pod Hunt's Orca adds 1 race to the Breach item (3 races now). Thresher Time I3 has 2 races and no
  finish by a person: the I3 drive waits on a finished race, not on anyone's fix.
- **2026-12-10:** Friction's Squirrel (4 more races, 10 now) is still on the no-rival-rows item, and the person table
  there counts 0 finished while the learner counts 9 of 10: check both in the same recorder fix.
- **2026-12-11:** Corona's Manta AI left 13 blooms when the person won in 139 s (second match that the AI does not
  finish); Corona joins the no-rival-rows item and the "finished" mismatch item with Friction.
- **2026-12-13:** only Stoat races (7, Slingshot I1-I4); nothing new to wait on.
- **2026-12-14:** Brood Rush joins the no-rival-rows item (5 races, no rival samples); Trawl adds 1 Jacks race to the
  `RampBoostAIPolicySO` item (Trawl 4 now); the Brood Rush "0 broods" item now reads AI wins in 3 of 5 new matches.
- **2026-12-12 (closed 2026-12-15):** Breakwater's Sparrow I2 now has a finished race (belac, 80 s).
- **2026-12-15:** Scurry's first Squirrel variant was written from person-won I4 races; judge it once Scurry records
  rival rows (the no-rival-rows item) and races are flown on a build with it. Scurry's person table still counts 0
  finished while the learner counts 7 of 15: same "finished" mismatch as Friction and Corona. Brittle Star Time adds
  1 race to the Brittle Star measure in To build.
- **2026-12-16:** Landslide is report only now (its controller steers the AI); a Landslide learner needs a measure
  against the cage-breaker stations, not the crystal, if its Rhino should ever learn there; whoever owns the Rhino's
  Landslide AI (Cleave's cage-breakers; merged by Garrett, #2489). Landslide joins the no-rival-rows item (5 races, no
  rival samples) and its person table counts 0 finished while the learner counts 4 of 6 (the "finished" mismatch).
  Flitstrike's Honeyguide (1 race) joins the borrowed-policy item; Spearline adds 1 Swordfish race to the
  `RampBoostAIPolicySO` item (7 now).
- **2026-12-20:** the Brood Rush arena-game item now also holds a first Rhino variant (proposed and dropped; a
  third time for the Dolphin and Manta numbers), and the AI seats won 7 of 9 new matches on
  `claude/project-thread-nntgin`: the "0 broods" item no longer reads that way. Skim Race has a second AI-won race
  counted as finished (the learner item at the top). Lantern Run's Angler rivals (0 of 5 finished, 2.4 rings/min,
  stalls spread over rings 0-3) join the Angler measure in To build: look at them with `/vessel-ai` once the Angler
  has a measure; whoever owns the Angler AI. Kelpwood adds 1 Angler race (3 waiting), Breach 1 Orca race (the Breach
  item, 3 there), Grizzly Time 1 and Brood Rush 4 Grizzly races (the `grizzly-v3` item).
- **2026-12-21:** **Windrow's Rhino AI seats scored 0 volume** (two Legendary seats, I2, one match; the person
  12607): one match, so watch; if a second reads the same, look at it with `/vessel-ai`; whoever owns the Rhino's
  Windrow AI. Windrow joins the no-rival-rows item (836 rival samples in the flight, no row in the rival report) and
  the "finished" mismatch item (the flight says not finished, the learner counts 2 of 2). Spearline adds 6 Swordfish
  races to the `RampBoostAIPolicySO` item (13 now; the AI won 2 of the 3 new matches with a result, so the measure is
  what is missing, not the AI). Marionette adds 1 Jewel Wasp race to To build (2 there).
- **2026-12-22:** nothing new to wait on. Skim Race's rival table still reads 0 rings and 0 of 88 finished while an
  AI seat shared the win (the rival ring progress item above), and the flight's `rivalDifficulty` field said Medium
  for Easy seats: check that field in the same recorder fix.
- **2026-12-23:** Riposte adds its first Swordfish race to the `RampBoostAIPolicySO` item (29 s, left early).
