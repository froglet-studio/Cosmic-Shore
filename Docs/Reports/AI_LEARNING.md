# AI learning: what the last races taught

Written by `Tools/Build/ai_learn.py --run` (the scheduled AI learning sweep, `Docs/AI_SYSTEM/AUTO_LEARNING.md`) on 2026-12-14 22:19 UTC. Nobody runs it by hand: every race flown in Unity reaches it on its own.

**6 new flight(s)** since the last learn.

## BroodRush

New flights: Grizzly 1, Meerkat 1, Rhino 2, Thresher 1.

- `learn_drives_from_flights --write`: OK. Assets/Resources/AIBoostPolicies/RhinoAIBoostPolicy_BroodRush.asset, Assets/Resources/AIBoostPolicies/DolphinAIBoostPolicy_BroodRush.asset, Assets/Resources/AIBoostPolicies/MantaSoarAITuning_BroodRush.asset.
- `learn_drives_from_flights --check`: OK. check: OK

- **Grizzly: measured, not written** - its AI bombs through GrizzlyTriggerBombConfigSO's autopilot fields, which do not load per mode, and jtgjones's grizzly-v3 is reworking the bomb triggers (15 unmerged commits): learn it once that lands.
- **Meerkat: measured, not written** - its boost policy StoatAIBoostPolicy (SkimRingAIPolicySO) presses SquirrelTubeActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I1 | 2 | 0 | - | 2 of 2 | 2026-11-21 06:19 |
| Dolphin | I2 | 9 | 0 | - | 1 of 3 | 2026-11-23 13:14 |
| Grizzly | I2 | 1 | 0 | - | 0 of 1 | 2026-12-14 12:17 |
| Manta | I1 | 3 | 0 | - | 1 of 1 | 2026-11-02 16:18 |
| Manta | I2 | 3 | 0 | - | 1 of 3 | 2026-11-30 15:13 |
| Meerkat | I2 | 1 | 0 | - | 1 of 1 | 2026-12-14 00:09 |
| Rhino | I1 | 1 | 0 | - | 1 of 1 | 2026-11-02 16:21 |
| Rhino | I2 | 2 | 0 | - | 1 of 2 | 2026-12-14 11:17 |
| Sparrow | I2 | 2 | 0 | - | 1 of 2 | 2026-11-14 21:35 |
| Squirrel | I1 | 2 | 0 | - | 2 of 2 | 2026-11-21 06:19 |
| Swordfish | I2 | 5 | 0 | - | 0 of 2 | 2026-11-19 20:17 |
| Thresher | I2 | 1 | 0 | - | 0 of 1 | 2026-12-14 12:38 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Trawl

New flights: Jacks 1.

- **Jacks: measured, not written** - no measure for RampBoostAIPolicySO yet (its policy RhinoAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Jacks | I1 | 3 | 0 | - | - | 2026-11-22 20:08 |
| Jacks | I4 | 1 | 0 | - | 1 of 1 | 2026-12-14 00:07 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Files the learners changed

- The learner wrote `DolphinAIBoostPolicy_BroodRush` (`stickBand` 0.291 -> 0.909, `engageRunwaySeconds` 1.795 -> 0.659,
  `alignDegrees` 90 -> 87.24, `spendAtCharge01` 0.92 -> 0.96), a first `RhinoAIBoostPolicy_BroodRush` and a first
  `MantaSoarAITuning_BroodRush` (`BoostStickBand` 0.025). **All three dropped by the sweep**: Brood Rush is held (see
  Waiting on). Nothing under `Assets/Resources/AIBoostPolicies` changed.

## What the sweep judged (2026-12-14)

6 new flights: Brood Rush 5 (Grizzly 1, Meerkat 1, Rhino 2, Thresher 1, all I2) and Trawl 1 (Jacks I4).
- **Brood Rush:** not written. It is still an arena game the learner writes into, with no decision on `HOLD`, so the
  Dolphin numbers (the same ones dropped on 2026-11-25 and 2026-12-01), the Manta's 0.025 Soar band (the band its AI
  cannot fly) and a first Rhino variant were all dropped. No rival rows were recorded in Brood Rush, so the AI could
  not be judged from samples; from the result table the AI side won 3 of the 5 new matches (Grizzly, Thresher and one
  Rhino), which is no longer the "AI seats took 0 broods" picture of 2026-11-23.
- **Grizzly and Meerkat (Brood Rush), Jacks (Trawl):** report only, as before (bomb-trigger rework, borrowed Stoat
  policy, no `RampBoostAIPolicySO` measure). The person won the Trawl I4 match.
- `promote_trained_drives.py --check`: OK.

## Waiting on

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
- **2026-12-12:** Breakwater's Sparrow I2 still has no race a person finished (2 races), so its I2 drive waits on one; Skim Race's rival ring progress still reads 0 of 80, though the result table now shows an AI winning.
- **2026-12-13:** only Stoat races (7, Slingshot I1-I4); nothing new to wait on.
- **2026-12-14:** Brood Rush joins the no-rival-rows item (5 races, no rival samples); Trawl adds 1 Jacks race to the
  `RampBoostAIPolicySO` item (Trawl 4 now); the Brood Rush "0 broods" item now reads AI wins in 3 of 5 new matches.
