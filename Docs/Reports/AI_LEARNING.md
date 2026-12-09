# AI learning: what the last races taught

Written by `Tools/Build/ai_learn.py --run` (the scheduled AI learning sweep, `Docs/AI_SYSTEM/AUTO_LEARNING.md`) on 2026-12-01 22:19 UTC. Nobody runs it by hand: every race flown in Unity reaches it on its own.

**3 new flight(s)** since the last learn.

## BroodRush

New flights: Manta 1.

- `learn_drives_from_flights --write`: OK. Assets/Resources/AIBoostPolicies/DolphinAIBoostPolicy_BroodRush.asset, Assets/Resources/AIBoostPolicies/MantaSoarAITuning_BroodRush.asset.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I1 | 2 | 0 | - | 2 of 2 | 2026-11-21 06:19 |
| Dolphin | I2 | 9 | 0 | - | 1 of 3 | 2026-11-23 13:14 |
| Manta | I1 | 3 | 0 | - | 1 of 1 | 2026-11-02 16:18 |
| Manta | I2 | 3 | 0 | - | 1 of 3 | 2026-11-30 15:13 |
| Rhino | I1 | 1 | 0 | - | 1 of 1 | 2026-11-02 16:21 |
| Sparrow | I2 | 2 | 0 | - | 1 of 2 | 2026-11-14 21:35 |
| Squirrel | I1 | 2 | 0 | - | 2 of 2 | 2026-11-21 06:19 |
| Swordfish | I2 | 5 | 0 | - | 0 of 2 | 2026-11-19 20:17 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Spearline

New flights: Swordfish 2.

- **Swordfish: measured, not written** - no measure for RampBoostAIPolicySO yet (its policy SwordfishAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Swordfish | I1 | 6 | 0 | - | 1 of 2 | 2026-11-30 19:31 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
swordfish     15      9   11.5   128       0%     0%    2/15   0: 16, 4: 3, 2: 1, 1: 1
```

## Files the learners changed

- none kept: the learner proposed the four Brood Rush files below, and the sweep dropped them (see "What the sweep judged")
  - `Assets/Resources/AIBoostPolicies/DolphinAIBoostPolicy_BroodRush.asset`
  - `Assets/Resources/AIBoostPolicies/MantaSoarAITuning_BroodRush.asset` (+ `.meta`)
  - `Docs/AI_SYSTEM/LEARNED_DRIVES_BroodRush.md`

## What the sweep judged (2026-12-01)

3 new flights, all on `bleeding-edge` builds (no AI asset under `Assets/Resources/AIBoostPolicies` changed since the
last sweep, so every one flew the current AI):

- **Brood Rush, Manta, I2, Legendary rivals** (Caleb's ledger, build `84cb271c84`, 2026-11-30 15:13): 90 s, the person
  placed 6th of 6 (7,939 against the winning AI's 93,337; every AI seat scored 17,129 to 93,337). The AIs beat the
  person by a wide margin, so there is nothing for numbers to fix. The learner rewrote `DolphinAIBoostPolicy_BroodRush`
  (`stickBand` 0.291 -> 0.909, `engageRunwaySeconds` 1.795 -> 0.659, `alignDegrees` 90 -> 87.24, `spendAtCharge01`
  0.92 -> 0.96; no new Dolphin race, the same proposal as 2026-11-25) and wrote a first `MantaSoarAITuning_BroodRush`
  with the 0.025 Soar band the Manta AI cannot fly (the Bloomrush item below). **Both dropped**: Brood Rush is an
  arena game whose hold is still Yash's and Garrett's call ("Waiting on"), and a first Manta variant must be checked
  against how the Manta AI aims, which this band fails. The flight is marked seen.
- **Spearline, Swordfish, I1** (Caleb's ledger, build `5d215267e1`, Hard rivals; and gradi's ledger, build
  `d194207375`, Legendary): the Ruby AIs won the first at 2:10.5 with the person 23 gates short; in the second the
  person's Jade team won at 1:54.7 and both Gold AIs ended 2 gates short of 40. Report only (no measure for
  `RampBoostAIPolicySO` yet). The rival report still reads 0 of 15 rings past index 0 for 16 stalls, against AIs
  that finish or end 2-3 gates short in the results table, so it is the ring-progress recorder gap below, not a
  stuck AI.
- `promote_trained_drives.py --check`: OK. No promoted drive was touched.

## Waiting on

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
- **The Shrike, the Meerkat and the Goby carry a borrowed boost policy that cannot act** (2026-11-22; the Goby's `SquirrelAIBoostPolicy` in Perch Run added 2026-11-24): the Shrike's
  `SparrowAIBoostPolicy` presses `BoostActionSO` and the Meerkat's `StoatAIBoostPolicy` presses `SquirrelTubeActionSO`,
  and neither hull binds that action. Their AIs race on their trained controllers (the Shrike won Thornline), so this
  is a missing piece, not a broken race; whoever owns those hulls in the elemental loop gives each its own policy
  (or none) before a learner can measure it.
- **Skim Race rival ring progress is not recorded** (0 rings, 0 of 68 finished, while the rivals won 6 of 7, 2026-11-28): same recorder fix as below. Spearline's Swordfish rivals read the same way (index 0 stalls in 15 races while they finish or end 2-3 gates short, 2026-12-01).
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
- **To build:** a Tiger Moth learner (Tapestry, Waystation, Dustup, Sirocco), a Jewel Wasp learner (Gorge 2, Marionette 1) and a
  Brittle Star measure (`BrittleStarSpeedModeAIPolicySO`, Flatline 4 races waiting).
