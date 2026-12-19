# AI learning: what the last races taught

Written by `Tools/Build/ai_learn.py --run` (the scheduled AI learning sweep, `Docs/AI_SYSTEM/AUTO_LEARNING.md`) on 2026-12-19 22:29 UTC. Nobody runs it by hand: every race flown in Unity reaches it on its own.

**998 new flight(s)** since the last learn.

## AstroLeague

New flights: Scarab 1, Swordfish 3.

- **Scarab: measured, not written** - ScarabAIBoostPolicy is switched off in AstroLeague (disabledInModes).
- **Swordfish: measured, not written** - no measure for RampBoostAIPolicySO yet (its policy SwordfishAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Scarab | I1 | 1 | 0 | - | 1 of 1 | 2026-11-02 16:49 |
| Swordfish | I2 | 3 | 0 | - | 1 of 2 | 2026-11-15 23:49 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Bends

New flights: Dolphin 1.

- **Dolphin: measured, not written** - DolphinAIBoostPolicy is switched off in Bends (disabledInModes).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I2 | 1 | 0 | - | - | 2026-10-28 23:57 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Bloomrush

New flights: Manta 20.

- `learn_drives_from_flights --write`: OK. Assets/Resources/AIBoostPolicies/MantaSoarAITuning_Bloomrush.asset.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Manta | I1 | 18 | 0 | - | 2 of 2 | 2026-11-22 23:16 |
| Manta | I3 | 2 | 0 | - | - | 2026-10-26 04:52 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Breach

New flights: Orca 3.

- **Orca: measured, not written** - its boost policy SparrowAIBoostPolicy (HoldBoostAIPolicySO) presses BoostActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Orca | I1 | 3 | 0 | - | 2 of 3 | 2026-12-11 15:26 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
orca           9     13   16.5   119       3%     9%    3/9    3: 1, 0: 1, 1: 1, 13: 1
```

## Breakwater

New flights: Sparrow 23.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Sparrow | I1 | 9 | 5 | 73 s | 1 of 3 | 2026-12-03 02:35 |
| Sparrow | I2 | 3 | 1 | 80 s | 2 of 2 | 2026-12-12 05:05 |
| Sparrow | I3 | 4 | 3 | 128 s | 3 of 4 | 2026-11-20 16:00 |
| Sparrow | I4 | 7 | 4 | 89 s | 2 of 5 | 2026-11-25 02:20 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
sparrow       43     22    9.7   106       8%     7%    7/43   0: 39, 1: 23, 5: 18, 10: 14
```

## BrittleStarTime

New flights: BrittleStar 3.

- **BrittleStar: measured, not written** - no measure for BrittleStarSpeedModeAIPolicySO yet (its policy BrittleStarAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| BrittleStar | I1 | 1 | 1 | 175 s | 1 of 1 | 2026-11-02 23:14 |
| BrittleStar | I2 | 1 | 1 | 79 s | 1 of 1 | 2026-12-10 01:21 |
| BrittleStar | I4 | 1 | 1 | 135 s | 1 of 1 | 2026-11-02 23:17 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
brittlestar     4     14    8.7    39       1%     3%    0/4    0: 3, 1: 3, 3: 2, 4: 2
```

## Broadside

New flights: Dolphin 2, Manta 9, Scarab 1, Sparrow 3, Squirrel 5, Urchin 2.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

- **Dolphin: measured, not written** - DolphinAIBoostPolicy is switched off in Broadside (disabledInModes).
- **Urchin: measured, not written** - the Urchin's riding is its modes' scene fields, not a drive asset (reported).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I2 | 2 | 0 | - | - | 2026-11-13 15:51 |
| Manta | I1 | 2 | 0 | - | - | 2026-10-23 14:16 |
| Manta | I2 | 7 | 0 | - | - | 2026-11-15 02:36 |
| Scarab | I2 | 1 | 0 | - | - | 2026-11-23 09:58 |
| Sparrow | I2 | 3 | 0 | - | - | 2026-11-13 20:25 |
| Squirrel | I2 | 5 | 0 | - | - | 2026-11-23 04:29 |
| Urchin | I2 | 2 | 0 | - | - | 2026-11-13 20:13 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## BroodRush

New flights: Dolphin 11, Grizzly 5, Manta 7, Meerkat 1, Rhino 8, Sparrow 2, Squirrel 2, Swordfish 5, Thresher 1.

- `learn_drives_from_flights --write`: OK. Assets/Resources/AIBoostPolicies/RhinoAIBoostPolicy_BroodRush.asset, Assets/Resources/AIBoostPolicies/DolphinAIBoostPolicy_BroodRush.asset, Assets/Resources/AIBoostPolicies/MantaSoarAITuning_BroodRush.asset.
- `learn_drives_from_flights --check`: OK. check: OK

- **Grizzly: measured, not written** - its AI bombs through GrizzlyTriggerBombConfigSO's autopilot fields, which do not load per mode, and jtgjones's grizzly-v3 is reworking the bomb triggers (15 unmerged commits): learn it once that lands.
- **Meerkat: measured, not written** - its boost policy StoatAIBoostPolicy (SkimRingAIPolicySO) presses SquirrelTubeActionSO, which this hull does not bind - the drive cannot act.
- **Swordfish: measured, not written** - no measure for RampBoostAIPolicySO yet (its policy SwordfishAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I1 | 2 | 0 | - | 2 of 2 | 2026-11-21 06:19 |
| Dolphin | I2 | 9 | 0 | - | 1 of 3 | 2026-11-23 13:14 |
| Grizzly | I2 | 5 | 0 | - | 0 of 5 | 2026-12-18 10:30 |
| Manta | I1 | 3 | 0 | - | 1 of 1 | 2026-11-02 16:18 |
| Manta | I2 | 4 | 0 | - | 1 of 3 | 2026-12-18 20:58 |
| Meerkat | I2 | 1 | 0 | - | 1 of 1 | 2026-12-14 00:09 |
| Rhino | I1 | 1 | 0 | - | 1 of 1 | 2026-11-02 16:21 |
| Rhino | I2 | 7 | 0 | - | 3 of 7 | 2026-12-17 16:23 |
| Sparrow | I2 | 2 | 0 | - | 1 of 2 | 2026-11-14 21:35 |
| Squirrel | I1 | 2 | 0 | - | 2 of 2 | 2026-11-21 06:19 |
| Swordfish | I2 | 5 | 0 | - | 0 of 2 | 2026-11-19 20:17 |
| Thresher | I2 | 1 | 0 | - | 0 of 1 | 2026-12-14 12:38 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## BurrowRun

New flights: Meerkat 2.

- **Meerkat: measured, not written** - its boost policy StoatAIBoostPolicy (SkimRingAIPolicySO) presses SquirrelTubeActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Meerkat | I1 | 2 | 0 | - | - | 2026-11-22 17:04 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
meerkat        2     10    8.4    72       0%     2%    0/2    1: 3, 0: 2
```

## Cleave

New flights: Rhino 4.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Rhino | I1 | 2 | 0 | - | - | 2026-10-26 13:02 |
| Rhino | I2 | 1 | 0 | - | - | 2026-10-26 13:52 |
| Rhino | I4 | 1 | 0 | - | 1 of 1 | 2026-10-26 12:59 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Corona

New flights: Manta 2.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Manta | I1 | 2 | 0 | - | 2 of 2 | 2026-12-10 23:53 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## DecoyRun

New flights: Jacks 1.

- **Jacks: measured, not written** - no measure for RampBoostAIPolicySO yet (its policy RhinoAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Jacks | I1 | 1 | 0 | - | 0 of 1 | 2026-11-22 17:01 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
jacks          2     12   19.0     0       0%    67%    1/2
```

## DenBuilder

New flights: Goby 1.

- **Goby: measured, not written** - its boost policy SquirrelAIBoostPolicy (SkimRingAIPolicySO) presses SquirrelTubeActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Goby | I1 | 1 | 0 | - | 1 of 1 | 2026-12-05 12:25 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## DogFight

New flights: Sparrow 9.

- **Sparrow: measured, not written** - SparrowAIBoostPolicy is switched off in DogFight (disabledInModes).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Sparrow | I1 | 9 | 0 | - | 2 of 4 | 2026-12-03 04:59 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Dustup

New flights: Butterfly 5, TigerMoth 4.

- **Butterfly: measured, not written** - its AI's one choice, Mass or Dust, is made by each Butterfly mode's controller (ButterflyAutopilotModeDriver) in code, and the recorder logs no Dust-mode bit: nothing to learn into yet.

**No learner reads these yet** (the sweep's to-do): TigerMoth.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Butterfly | I1 | 1 | 0 | - | - | 2026-10-23 13:58 |
| Butterfly | I2 | 3 | 0 | - | - | 2026-10-29 01:46 |
| Butterfly | I4 | 1 | 0 | - | 0 of 1 | 2026-10-28 22:11 |
| TigerMoth | I1 | 1 | 0 | - | - | 2026-11-10 07:58 |
| TigerMoth | I3 | 3 | 0 | - | 0 of 2 | 2026-12-05 15:46 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Flatline

New flights: BrittleStar 4.

- **BrittleStar: measured, not written** - no measure for BrittleStarSpeedModeAIPolicySO yet (its policy BrittleStarAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| BrittleStar | I1 | 1 | 0 | - | - | 2026-11-21 01:58 |
| BrittleStar | I2 | 1 | 0 | - | 1 of 1 | 2026-11-10 05:23 |
| BrittleStar | I4 | 2 | 0 | - | 1 of 2 | 2026-11-10 06:16 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Flitstrike

New flights: Honeyguide 1.

- **Honeyguide: measured, not written** - its boost policy SparrowAIBoostPolicy (HoldBoostAIPolicySO) presses BoostActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Honeyguide | I1 | 1 | 0 | - | 1 of 1 | 2026-12-09 01:55 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Friction

New flights: Squirrel 11.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Squirrel | I1 | 3 | 0 | - | 3 of 3 | 2026-12-10 09:23 |
| Squirrel | I2 | 4 | 0 | - | 3 of 3 | 2026-12-10 09:25 |
| Squirrel | I3 | 2 | 0 | - | 2 of 2 | 2026-12-10 09:17 |
| Squirrel | I4 | 2 | 0 | - | - | 2026-12-10 09:28 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Fulmen

New flights: Stoat 1.

- **Stoat: measured, not written** - its ability is still being made (Yash, 2026-11-10: "The stoat is not ready, ignore its AI, I'm trying to make the Stoat ability better"): reported, never written, until Yash says the kit is ready.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Stoat | I4 | 1 | 0 | - | 0 of 1 | 2026-12-05 14:44 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Glasshouse

New flights: Angler 2.

- **Angler: measured, not written** - no measure for AnglerLeapfrogAIPolicySO yet (its policy AnglerAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Angler | I3 | 2 | 0 | - | 1 of 2 | 2026-12-09 01:46 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Gorge

New flights: JewelWasp 3.

**No learner reads these yet** (the sweep's to-do): JewelWasp.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| JewelWasp | I1 | 1 | 0 | - | - | 2026-11-22 20:10 |
| JewelWasp | I2 | 1 | 0 | - | 0 of 1 | 2026-12-05 12:19 |
| JewelWasp | I4 | 1 | 0 | - | - | 2026-11-16 19:37 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## GrizzlyCharge

New flights: Grizzly 13.

- **Grizzly: measured, not written** - its AI bombs through GrizzlyTriggerBombConfigSO's autopilot fields, which do not load per mode, and jtgjones's grizzly-v3 is reworking the bomb triggers (15 unmerged commits): learn it once that lands.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Grizzly | I1 | 13 | 0 | - | 2 of 2 | 2026-11-26 07:37 |
| Unknown | I1 | 1 | 0 | - | - | 2026-10-17 06:02 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## GrizzlyTime

New flights: Grizzly 21.

- **Grizzly: measured, not written** - its AI bombs through GrizzlyTriggerBombConfigSO's autopilot fields, which do not load per mode, and jtgjones's grizzly-v3 is reworking the bomb triggers (15 unmerged commits): learn it once that lands.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Grizzly | I1 | 4 | 0 | - | 0 of 2 | 2026-12-04 06:11 |
| Grizzly | I2 | 2 | 2 | 81 s | 2 of 2 | 2026-11-19 02:58 |
| Grizzly | I3 | 1 | 1 | 108 s | 1 of 1 | 2026-11-16 19:40 |
| Grizzly | I4 | 14 | 6 | 106 s | 6 of 11 | 2026-12-19 01:24 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
grizzly       32      9    4.5    52       1%     2%    7/32   0: 39, 1: 32, 3: 19, 2: 18
```

## Harvest

New flights: Thresher 1.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Thresher | I4 | 1 | 0 | - | - | 2026-11-11 02:52 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Headlong

New flights: Rhino 2.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Rhino | I1 | 1 | 1 | 85 s | 1 of 1 | 2026-11-12 22:52 |
| Rhino | I4 | 1 | 1 | 146 s | 1 of 1 | 2026-11-12 22:56 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
rhino          4      6    4.0   294      10%     1%    0/4    0: 4, 2: 3, 3: 3, 1: 2
```

## Hedgerow

New flights: Serpent 2.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Serpent | I1 | 2 | 0 | - | 1 of 2 | 2026-12-02 13:00 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Hijack

New flights: Urchin 2.

- **Urchin: measured, not written** - the Urchin's riding is its modes' scene fields, not a drive asset (reported).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Urchin | I1 | 2 | 0 | - | 1 of 1 | 2026-10-31 13:17 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## IceShelf

New flights: Orca 1.

- **Orca: measured, not written** - its boost policy SparrowAIBoostPolicy (HoldBoostAIPolicySO) presses BoostActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Orca | I2 | 1 | 0 | - | 1 of 1 | 2026-12-05 12:22 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Jackstraw

New flights: Thresher 14.

- **Thresher: measured, not written** - its controller steers the AI (JackstrawHunter, at its rival: SetExternalTargetProvider), not at the crystal the learner measures against, and the mode's AI is Shombith's: reported, never written.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Thresher | I1 | 12 | 0 | - | - | 2026-12-02 12:56 |
| Thresher | I2 | 1 | 0 | - | 0 of 1 | 2026-11-16 19:46 |
| Thresher | I3 | 1 | 0 | - | - | 2026-11-10 05:27 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Joust

New flights: Squirrel 2.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Squirrel | I1 | 2 | 0 | - | - | 2026-11-25 20:24 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Kelpwood

New flights: Angler 6.

- **Angler: measured, not written** - no measure for AnglerLeapfrogAIPolicySO yet (its policy AnglerAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Angler | I2 | 3 | 0 | - | 2 of 3 | 2026-12-09 01:37 |
| Angler | I4 | 3 | 0 | - | 1 of 1 | 2026-11-12 21:53 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Landslide

New flights: Rhino 6.

- **Rhino: measured, not written** - its controller steers the AI (CleaveController's cage-breakers: SetExternalTargetProvider, to stations outside the arena and raid targets), not at the crystal the learner measures against: reported, never written.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Rhino | I1 | 3 | 0 | - | - | 2026-11-21 00:50 |
| Rhino | I4 | 3 | 0 | - | 3 of 3 | 2026-12-15 23:40 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## LanternRun

New flights: Angler 5.

- **Angler: measured, not written** - no measure for AnglerLeapfrogAIPolicySO yet (its policy AnglerAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Angler | I1 | 1 | 0 | - | - | 2026-11-02 03:48 |
| Angler | I4 | 4 | 2 | 239 s | 2 of 2 | 2026-12-19 01:21 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
angler         5      3    2.4    40       2%     6%    0/5    0: 6, 1: 5, 2: 5, 3: 5
```

## Marionette

New flights: JewelWasp 1.

**No learner reads these yet** (the sweep's to-do): JewelWasp.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| JewelWasp | I1 | 1 | 0 | - | - | 2026-11-22 20:11 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## PerchRun

New flights: Goby 13.

- **Goby: measured, not written** - its boost policy SquirrelAIBoostPolicy (SkimRingAIPolicySO) presses SquirrelTubeActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Goby | I1 | 11 | 4 | 28 s | 4 of 9 | 2026-11-26 01:18 |
| Goby | I2 | 2 | 0 | - | - | 2026-11-25 11:51 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
goby          13     16   23.8     0       0%    65%    8/13   6: 1
```

## PodHunt

New flights: Orca 3.

- **Orca: measured, not written** - its boost policy SparrowAIBoostPolicy (HoldBoostAIPolicySO) presses BoostActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Orca | I2 | 3 | 0 | - | 1 of 3 | 2026-12-09 02:03 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Railrush

New flights: Urchin 1.

- **Urchin: measured, not written** - the Urchin's riding is its modes' scene fields, not a drive asset (reported).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Urchin | I1 | 1 | 0 | - | - | 2026-11-21 02:16 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Rampage

New flights: Dolphin 2.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I1 | 1 | 0 | - | - | 2026-11-05 09:38 |
| Dolphin | I3 | 1 | 0 | - | 0 of 1 | 2026-11-11 03:04 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Redline

New flights: Manta 6.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Manta | I1 | 4 | 2 | 78 s | 3 of 4 | 2026-12-04 06:31 |
| Manta | I2 | 1 | 0 | - | 0 of 1 | 2026-12-11 15:32 |
| Manta | I3 | 1 | 0 | - | 1 of 1 | 2026-12-10 01:18 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
manta         20     54   29.7   432       0%     1%    4/20   0: 4, 1: 3, 2: 1
```

## Regatta

New flights: Dolphin 21, Manta 25, Rhino 10, Scarab 3, Serpent 2, Sparrow 67, Squirrel 83, Stoat 14, Thresher 2, Urchin 7.

**On hold, not written:** the AIs train in their own minigames; Regatta is rebuilt from those skills later (Yash, 2026-10-27).


- **Stoat: measured, not written** - its ability is still being made (Yash, 2026-11-10: "The stoat is not ready, ignore its AI, I'm trying to make the Stoat ability better"): reported, never written, until Yash says the kit is ready.
- **Urchin: measured, not written** - the Urchin's riding is its modes' scene fields, not a drive asset (reported).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I1 | 3 | 0 | - | 0 of 1 | 2026-11-03 11:44 |
| Dolphin | I2 | 13 | 1 | 49 s | 0 of 8 | 2026-11-23 23:25 |
| Dolphin | I3 | 1 | 0 | - | 0 of 1 | 2026-10-30 20:08 |
| Dolphin | I4 | 4 | 0 | - | 0 of 4 | 2026-11-06 15:10 |
| Manta | I1 | 10 | 5 | 29 s | 0 of 1 | 2026-11-23 05:00 |
| Manta | I2 | 8 | 1 | 55 s | 1 of 7 | 2026-11-23 09:52 |
| Manta | I3 | 2 | 1 | 51 s | - | 2026-10-20 17:48 |
| Manta | I4 | 5 | 3 | 75 s | - | 2026-10-20 17:45 |
| Rhino | I1 | 1 | 1 | 36 s | - | 2026-10-20 17:54 |
| Rhino | I2 | 4 | 0 | - | 0 of 4 | 2026-11-19 20:08 |
| Rhino | I3 | 5 | 1 | 61 s | - | 2026-10-20 18:02 |
| Scarab | I2 | 3 | 0 | - | - | 2026-10-25 21:56 |
| Serpent | I3 | 2 | 1 | 164 s | - | 2026-10-17 04:54 |
| Sparrow | I1 | 62 | 1 | 64 s | 0 of 32 | 2026-11-03 11:39 |
| Sparrow | I2 | 2 | 1 | 58 s | 1 of 2 | 2026-12-04 01:19 |
| Sparrow | I3 | 1 | 0 | - | - | 2026-10-23 00:14 |
| Sparrow | I4 | 2 | 0 | - | - | 2026-10-23 00:10 |
| Squirrel | I1 | 60 | 2 | 104 s | 0 of 1 | 2026-11-23 05:09 |
| Squirrel | I2 | 8 | 0 | - | 1 of 5 | 2026-11-23 23:25 |
| Squirrel | I3 | 11 | 4 | 117 s | - | 2026-10-17 01:44 |
| Squirrel | I4 | 4 | 1 | 152 s | 0 of 4 | 2026-11-06 15:44 |
| Stoat | I1 | 2 | 0 | - | 0 of 1 | 2026-11-03 11:31 |
| Stoat | I2 | 9 | 0 | - | 1 of 7 | 2026-11-06 05:37 |
| Stoat | I3 | 1 | 0 | - | 1 of 1 | 2026-10-31 05:38 |
| Stoat | I4 | 2 | 0 | - | 0 of 2 | 2026-11-06 05:19 |
| Thresher | I2 | 2 | 0 | - | 0 of 1 | 2026-11-23 12:51 |
| Unknown | I1 | 4 | 0 | - | - | 2026-10-16 17:39 |
| Urchin | I1 | 2 | 2 | 55 s | - | 2026-10-17 03:18 |
| Urchin | I3 | 5 | 2 | 76 s | 1 of 1 | 2026-10-30 17:08 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
urchin        79     24   23.0   300       0%     3%   42/79   5: 6, 2: 5, 3: 5, 1: 4
thresher      14     24   22.2   184       0%     3%    7/14   4: 2, 0: 2, 6: 2, 1: 1
shrike         7     22   21.7     0       1%    66%    0/7    3: 3, 6: 3, 5: 2
brittlestar     8     20   19.4   206       2%     7%    0/8    1: 3, 4: 2
goby           9     19   19.2   101       2%    14%    0/9    5: 1
swordfish      5     17   16.3   125       2%     0%    0/5    4: 2, 5: 2, 6: 2
squirrel      81     17   14.3   153       0%     1%   15/81   2: 10, 4: 9, 3: 8, 1: 7
scarab        17     23   13.0   321       0%     1%    6/17   1: 11, 7: 9, 6: 9, 0: 7
stoat         26     19   11.9   138       1%     1%    8/26   7: 15, 6: 15, 3: 14, 4: 13
sparrow       30     16   11.6   112       0%     4%    3/30   1: 14, 5: 13, 4: 11, 2: 11
serpent       32     14   11.3   158       1%     0%    2/32   6: 11, 7: 8, 0: 8, 3: 6
tigermoth     10      9   11.1    67       2%    11%    0/10   5: 4, 0: 2, 6: 2
rhino         71     11   10.9   124       1%     1%    9/71   5: 37, 4: 33, 1: 31, 2: 29
manta        103     13    9.3   238       0%     1%    7/103  3: 53, 1: 41, 4: 35, 2: 33
dolphin       92     13    8.3    96       0%     8%    5/92   5: 63, 4: 49, 3: 46, 2: 37
```

## Salvo

New flights: Sparrow 1.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Sparrow | I1 | 1 | 0 | - | 0 of 1 | 2026-12-02 12:55 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## ScarabRally

New flights: Scarab 10.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Scarab | I1 | 7 | 2 | 62 s | 2 of 3 | 2026-11-15 01:56 |
| Scarab | I4 | 3 | 0 | - | 0 of 1 | 2026-11-15 01:49 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
scarab        10     12    7.2   220       0%     0%    2/10   8: 7, 5: 6, 3: 5, 2: 3
```

## ScarabScramble

New flights: Scarab 7.

- **Scarab: measured, not written** - ScarabAIBoostPolicy is switched off in ScarabScramble (disabledInModes).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Scarab | I1 | 6 | 0 | - | 2 of 3 | 2026-12-04 14:59 |
| Scarab | I4 | 1 | 0 | - | - | 2026-10-26 20:16 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Scurry

New flights: Squirrel 15.

- `learn_drives_from_flights --write`: OK. Assets/Resources/AIBoostPolicies/SquirrelAIBoostPolicy_Scurry.asset.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Squirrel | I1 | 11 | 0 | - | - | 2026-12-04 14:49 |
| Squirrel | I2 | 2 | 0 | - | - | 2026-11-21 01:29 |
| Squirrel | I4 | 2 | 0 | - | 2 of 2 | 2026-12-10 01:15 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## SerpentGulag

New flights: Serpent 5.

- **Serpent: measured, not written** - its controller steers the AI (SerpentGulagMarksman, to a sniper post: SetExternalTargetProvider), not at the crystal the learner measures against, and the mode's AI is Shombith's: reported, never written.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Serpent | I1 | 1 | 0 | - | - | 2026-11-01 02:16 |
| Serpent | I2 | 1 | 0 | - | 0 of 1 | 2026-11-01 02:44 |
| Serpent | I3 | 1 | 0 | - | - | 2026-11-01 02:45 |
| Serpent | I4 | 2 | 0 | - | 0 of 1 | 2026-11-07 21:06 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## SerpentHood

New flights: Serpent 9.

- **Serpent: measured, not written** - its controller steers the AI (SerpentHoodMarksman, round the rim to a perch: SetExternalTargetProvider), not at the crystal the learner measures against, and the mode's AI is Shombith's: reported, never written.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Serpent | I1 | 3 | 0 | - | 1 of 1 | 2026-12-19 01:21 |
| Serpent | I4 | 6 | 0 | - | 4 of 6 | 2026-12-07 19:16 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## SerpentTime

New flights: Serpent 29.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Serpent | I1 | 15 | 9 | 64 s | 9 of 14 | 2026-11-20 16:03 |
| Serpent | I2 | 3 | 0 | - | 0 of 2 | 2026-10-31 18:57 |
| Serpent | I3 | 5 | 1 | 111 s | 1 of 5 | 2026-11-01 02:56 |
| Serpent | I4 | 6 | 2 | 98 s | 2 of 4 | 2026-11-07 21:11 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
serpent       54     13    8.1   107       1%     4%   13/54   0: 40, 5: 28, 2: 21, 4: 20
```

## Shatterplane

New flights: BrittleStar 1.

- **BrittleStar: measured, not written** - no measure for BrittleStarSpeedModeAIPolicySO yet (its policy BrittleStarAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| BrittleStar | I4 | 1 | 0 | - | 1 of 1 | 2026-11-11 02:55 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Shockfront

New flights: Stoat 2.

- **Stoat: measured, not written** - its ability is still being made (Yash, 2026-11-10: "The stoat is not ready, ignore its AI, I'm trying to make the Stoat ability better"): reported, never written, until Yash says the kit is ready.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Stoat | I2 | 2 | 0 | - | 1 of 2 | 2026-12-09 02:01 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Sirocco

New flights: TigerMoth 2.

**No learner reads these yet** (the sweep's to-do): TigerMoth.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| TigerMoth | I2 | 1 | 0 | - | 1 of 1 | 2026-12-02 00:38 |
| TigerMoth | I3 | 1 | 0 | - | 1 of 1 | 2026-11-16 19:44 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Skein

New flights: Urchin 11.

- **Urchin: measured, not written** - the Urchin's riding is its modes' scene fields, not a drive asset (reported).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Unknown | I1 | 1 | 0 | - | - | 2026-10-16 13:09 |
| Unknown | I3 | 1 | 0 | - | - | 2026-10-16 18:29 |
| Urchin | I1 | 10 | 0 | - | 9 of 9 | 2026-11-23 00:15 |
| Urchin | I3 | 1 | 0 | - | - | 2026-10-16 18:35 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
urchin        26     22   19.8   208       1%     0%   10/26   1: 6, 4: 3, 12: 3, 11: 3
```

## SkimRace

New flights: Squirrel 45.

- `learn_from_flights --mode SkimRace --write`: OK. wrote Docs/AI_SYSTEM/LEARNED_FROM_FLIGHTS_SkimRace.md

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Squirrel | I1 | 27 | 3 | 58 s | 3 of 14 | 2026-12-13 01:37 |
| Squirrel | I2 | 15 | 0 | - | 0 of 7 | 2026-11-17 02:02 |
| Squirrel | I3 | 2 | 0 | - | 0 of 1 | 2026-12-10 09:19 |
| Squirrel | I4 | 1 | 0 | - | - | 2026-10-31 17:16 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
squirrel      85      0    0.0   180       1%     2%    0/85   0: 83
```

## Slingshot

New flights: Stoat 148.

- **Stoat: measured, not written** - its ability is still being made (Yash, 2026-11-10: "The stoat is not ready, ignore its AI, I'm trying to make the Stoat ability better"): reported, never written, until Yash says the kit is ready.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Stoat | I1 | 47 | 16 | 48 s | 18 of 47 | 2026-12-13 01:41 |
| Stoat | I2 | 22 | 1 | 75 s | 1 of 21 | 2026-12-13 22:08 |
| Stoat | I3 | 22 | 1 | 90 s | 1 of 20 | 2026-11-21 05:03 |
| Stoat | I4 | 57 | 0 | - | 1 of 51 | 2026-12-12 22:48 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
stoat        294     15   14.8   140       0%     1%  129/294  0: 89, 1: 39, 5: 28, 7: 22
```

## SlipLine

New flights: Honeyguide 5.

- **Honeyguide: measured, not written** - its boost policy SparrowAIBoostPolicy (HoldBoostAIPolicySO) presses BoostActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Honeyguide | I1 | 4 | 1 | 156 s | 1 of 1 | 2026-11-15 02:25 |
| Honeyguide | I3 | 1 | 0 | - | - | 2026-12-02 00:40 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
honeyguide     7      2    5.4    35       9%     5%    0/7    1: 7, 3: 2, 8: 1, 9: 1
```

## Snap

New flights: Goby 2.

- **Goby: measured, not written** - its boost policy SquirrelAIBoostPolicy (SkimRingAIPolicySO) presses SquirrelTubeActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Goby | I3 | 2 | 0 | - | - | 2026-12-06 02:40 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Spearline

New flights: Swordfish 7.

- **Swordfish: measured, not written** - no measure for RampBoostAIPolicySO yet (its policy SwordfishAIBoostPolicy).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Swordfish | I1 | 7 | 0 | - | 1 of 2 | 2026-12-16 13:54 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
swordfish     18      8   12.1   132       0%     0%    2/18   0: 19, 4: 3, 2: 2, 1: 1
```

## Switchback

New flights: Dolphin 83.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Dolphin | I1 | 33 | 10 | 58 s | 11 of 20 | 2026-11-20 19:54 |
| Dolphin | I2 | 20 | 12 | 80 s | 8 of 10 | 2026-12-11 15:29 |
| Dolphin | I3 | 3 | 0 | - | 0 of 2 | 2026-10-29 07:13 |
| Dolphin | I4 | 20 | 4 | 106 s | 1 of 9 | 2026-11-04 15:41 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
dolphin      145     15    7.5    85       4%     3%   30/145  0: 134, 3: 40, 7: 33, 6: 33
```

## Tandava

New flights: Squirrel 1.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Squirrel | I1 | 1 | 0 | - | - | 2026-10-25 18:48 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Tapestry

New flights: Butterfly 1, TigerMoth 5.

- **Butterfly: measured, not written** - its AI's one choice, Mass or Dust, is made by each Butterfly mode's controller (ButterflyAutopilotModeDriver) in code, and the recorder logs no Dust-mode bit: nothing to learn into yet.

**No learner reads these yet** (the sweep's to-do): TigerMoth.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Butterfly | I1 | 1 | 0 | - | - | 2026-10-23 14:03 |
| TigerMoth | I1 | 3 | 0 | - | 1 of 1 | 2026-11-01 17:42 |
| TigerMoth | I3 | 2 | 0 | - | 1 of 2 | 2026-12-09 01:44 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Thornline

New flights: Shrike 1.

- **Shrike: measured, not written** - its boost policy SparrowAIBoostPolicy (HoldBoostAIPolicySO) presses BoostActionSO, which this hull does not bind - the drive cannot act.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Shrike | I1 | 1 | 0 | - | 0 of 1 | 2026-11-22 17:02 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
shrike         2     12   17.4     0       2%    62%    1/2    5: 1, 6: 1
```

## ThresherTime

New flights: Thresher 34.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Thresher | I1 | 13 | 5 | 65 s | 4 of 7 | 2026-11-22 07:47 |
| Thresher | I2 | 13 | 4 | 84 s | 6 of 12 | 2026-12-04 06:28 |
| Thresher | I3 | 2 | 0 | - | 0 of 2 | 2026-12-10 01:24 |
| Thresher | I4 | 6 | 2 | 120 s | 3 of 6 | 2026-12-05 03:29 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
thresher      66     12    6.4   174       1%     0%   16/66   0: 70, 1: 47, 2: 46, 5: 37
```

## Tollway

New flights: Scarab 1.

- **Scarab: measured, not written** - ScarabAIBoostPolicy is switched off in Tollway (disabledInModes).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Scarab | I1 | 1 | 0 | - | - | 2026-11-23 13:38 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Trawl

New flights: Jacks 4.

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

## Undertow

New flights: Scarab 10.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Scarab | I1 | 7 | 0 | - | 2 of 4 | 2026-12-08 05:03 |
| Scarab | I2 | 3 | 0 | - | 2 of 3 | 2026-12-09 02:05 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Warpline

New flights: Meerkat 4, Stoat 20.

- **Meerkat: measured, not written** - its boost policy StoatAIBoostPolicy (SkimRingAIPolicySO) presses SquirrelTubeActionSO, which this hull does not bind - the drive cannot act.
- **Stoat: measured, not written** - its ability is still being made (Yash, 2026-11-10: "The stoat is not ready, ignore its AI, I'm trying to make the Stoat ability better"): reported, never written, until Yash says the kit is ready.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Meerkat | I4 | 4 | 0 | - | 0 of 3 | 2026-12-03 06:52 |
| Stoat | I1 | 5 | 5 | 87 s | - | 2026-10-25 07:33 |
| Stoat | I2 | 3 | 3 | 66 s | 1 of 1 | 2026-10-27 00:16 |
| Stoat | I3 | 6 | 6 | 79 s | 6 of 6 | 2026-10-27 00:18 |
| Stoat | I4 | 6 | 3 | 77 s | 3 of 6 | 2026-10-27 01:27 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
meerkat        8      8    5.2    80       3%     1%    3/8    1: 14, 2: 14, 0: 12, 3: 11
stoat         40      4    2.7   140       8%     1%    3/40   0: 46, 2: 29, 3: 27, 1: 26
```

## Waystation

New flights: Butterfly 2, TigerMoth 10.

- **Butterfly: measured, not written** - its AI's one choice, Mass or Dust, is made by each Butterfly mode's controller (ButterflyAutopilotModeDriver) in code, and the recorder logs no Dust-mode bit: nothing to learn into yet.

**No learner reads these yet** (the sweep's to-do): TigerMoth.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Butterfly | I1 | 2 | 1 | 205 s | - | 2026-10-21 15:32 |
| TigerMoth | I1 | 3 | 2 | 155 s | 2 of 3 | 2026-12-03 02:38 |
| TigerMoth | I4 | 7 | 2 | 143 s | 2 of 4 | 2026-11-12 19:23 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
tigermoth     14     16    6.3    45       9%     1%    3/14   0: 14, 1: 12, 7: 10, 2: 9
butterfly      2      0    0.0    50      24%     3%    0/2    0: 2
```

## WaystationPrototype

New flights: TigerMoth 2.

**No learner reads these yet** (the sweep's to-do): TigerMoth.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| TigerMoth | I1 | 1 | 1 | 223 s | 1 of 1 | 2026-11-01 02:36 |
| TigerMoth | I4 | 1 | 0 | - | - | 2026-11-01 02:49 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
tigermoth      2      4    2.0    67       1%     1%    0/2    0: 2, 2: 1, 3: 1, 1: 1
```

## WildlifeLiberation

New flights: Sparrow 7.

- **Sparrow: measured, not written** - SparrowAIBoostPolicy is switched off in WildlifeLiberation (disabledInModes).

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Sparrow | I1 | 1 | 0 | - | - | 2026-12-08 00:15 |
| Sparrow | I3 | 6 | 0 | - | 2 of 2 | 2026-11-15 02:05 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Windrow

New flights: Rhino 1.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Rhino | I1 | 1 | 0 | - | 1 of 1 | 2026-11-18 00:29 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## WrasseRun

New flights: Wrasse 9.

- **Wrasse: measured, not written** - its boost is the crew's: KiteNavigator spends a saved boost while the next ring is aiBoostRingDistance away (AIPilotWantsBoost, KiteNavigatorConfig), which does not load per mode; its AIPilot names no policy.

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Wrasse | I1 | 9 | 1 | 94 s | 0 of 4 | 2026-10-31 13:26 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
wrasse        14     15    8.7   108       1%     1%    6/14   0: 17, 3: 6, 7: 3, 1: 3
```

## WreckingBall

New flights: Scarab 1.

- `learn_drives_from_flights --write`: OK. nothing.
- `learn_drives_from_flights --check`: OK. check: OK

The person, every recorded race in this mode:

| Hull | Intensity | Races | Finished | Fastest | You won (matches with a result) | Last raced |
|---|---|---:|---:|---:|---:|---|
| Scarab | I1 | 1 | 0 | - | - | 2026-10-22 23:45 |

The AI rivals in those races (`regatta_rival_report.py`; judge only races flown after the AI last changed: `git log -1 --format=%cI -- <the AI's files>`):

```
hull       races  rings  r/min   u/s  circling  stuck finished  worst rings (index: stalls)
```

## Files the learners changed

- `Assets/Resources/AIBoostPolicies/DolphinAIBoostPolicy_BroodRush.asset`
- `Assets/Resources/AIBoostPolicies/MantaSoarAITuning_BroodRush.asset`
- `Assets/Resources/AIBoostPolicies/MantaSoarAITuning_BroodRush.asset.meta`
- `Assets/Resources/AIBoostPolicies/RhinoAIBoostPolicy_BroodRush.asset`
- `Assets/Resources/AIBoostPolicies/RhinoAIBoostPolicy_BroodRush.asset.meta`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Bloomrush.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Breakwater.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Broadside.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_BroodRush.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Cleave.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Corona.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Friction.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Harvest.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Headlong.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Hedgerow.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Joust.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Rampage.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Redline.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Salvo.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_ScarabRally.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Scurry.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_SerpentTime.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Switchback.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Tandava.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_ThresherTime.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Undertow.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_Windrow.md`
- `Docs/AI_SYSTEM/LEARNED_DRIVES_WreckingBall.md`
- `Docs/AI_SYSTEM/LEARNED_FROM_FLIGHTS_SkimRace.md`

## What the sweep judged (2026-12-20)

The 2026-12-16 sweep changed `learn_drives_from_flights.py` (Landslide report only), so every flight counted as new
again (998) and all were relearned; 18 are races not seen before: Brood Rush 10 (Rhino 5, Grizzly 4, Manta 1, all
I2), Skim Race 2, and 1 each of Breach, Friction, Kelpwood, Grizzly Time, Lantern Run and Serpent Hood.
- **The full relearn moved no kept number:** outside Brood Rush no policy asset changed; 20 learned docs changed only
  their date, Friction's counts its one new I3 race (11 flights, 10 finished), and `LEARNED_DRIVES_Joust.md` is new
  (written by the relearn, no asset).
- **Brood Rush (dropped, the standing arena-game item):** the relearn proposed the same Dolphin numbers as on
  2026-11-25 and 2026-12-01 (`stickBand` 0.291 -> 0.909, `engageRunwaySeconds` 1.795 -> 0.659), the same first
  `MantaSoarAITuning_BroodRush` (`BoostStickBand` 0.025) and, new, a first `RhinoAIBoostPolicy_BroodRush`
  (`alignDegrees` 90, `stickBand` 0.141, `engageRunwaySeconds` 2.915) from belac's five I2 Rhino races. None kept.
  The AI seats won 7 of the 9 new matches with a result (Grizzly 0 of 4 for the person, Rhino 2 of 5), all flown on
  `claude/project-thread-nntgin`, so they measure that branch's Brood Rush, not this one's.
- **Skim Race (report only):** belac's 2026-12-11 I1 race, which the AI won (17 of 24 for the person in 34.8 s), is
  now the fastest of the "fastest 3 finished" the learner measures: the open learner item below, a second race.
- **Breach, Kelpwood, Lantern Run, Serpent Hood, Grizzly Time:** report only or no measure, nothing to write. Yash's
  three 2026-12-19 races are 3 to 20 s long with no result, so they judge nothing. Lantern Run's Angler rivals have
  finished 0 of 5 at 2.4 rings/min.
- `promote_trained_drives.py --check`: OK. `learn_drives_from_flights --check`: OK.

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
