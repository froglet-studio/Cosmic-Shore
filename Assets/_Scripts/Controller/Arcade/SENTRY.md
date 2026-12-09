# Sentry (`GameModes.Sentry = 105`)

The Meerkat's **CHARGE** game (`Docs/ElementalLoop/GAME_KIT_ROSTER.md` row 15). It is a guard war round a heart of omni
crystals. Turn **Sentinel Mode** on (Y). Every soliton you form then leaves a sentinel standing at its way in, an
afterimage of the hull. The sentinel zaps any rival hull inside its guard about five times a second
(`MeerkatSolitonKit.ZapVessel`, MEERKAT.md §10.3). **Every zap is one point**, and the first DOMAIN to the target wins.
The kit already reports a zap as a Bullet-class combat hit in every mode, so the mode only pays for it.

| | |
|---|---|
| Scene | `MinigameSentry.unity`, cloned from `MinigameCorona.unity` (cells, spawn ring and heart crystals kept) |
| Controller | `Sentry/SentryController.cs : MultiplayerDomainGamesController` (Kelpwood's shape) |
| Metric | `ScoringMetric.CombatPoints`, reused. `SentryScoringRuleSO` pays `zapPoints` for `CombatHitClass.Bullet` only and reads `BulletHitsLanded` as the breakdown |
| Turn monitor | `TurnMonitors/SentryZapTurnMonitor.cs : CombatPointTurnMonitorBase` |
| Target | `EndConditionOverridesSO.sentryZapTarget` (**40**, an estimate). The generator fails if the zap cooldown stops being 0 (the rate the target was sized for) |
| Comeback | **0.12** a point: a quarter-of-target deficit (10 zaps) buys 1.2 element levels |
| Arena | Corona's four cell configs: I1 Halo (one shell, eight gates), I2 Corona, I3 Chromosphere, I4 Flare (four shells, four narrow rimmed gates, one crystal). Every pilot comes in through the gates for the heart, so the gates and the heart are where a sentinel pays |
| Players | 2-4, 2-3 domains (a duel: you cannot zap a teammate) |
| AI | `MeerkatArcadeSteer` with `PickGuardPost`. The AI either holds the heart (`aiHoldHeartChance`, RISING with level to 1 at Legendary) by steering for points within `aiHeartAimRadius` of it (tighter with level), or leads the nearest rival by `aiLeadSeconds`. Trained 2026-12-03 in the real game (below, "AI (step 3)"). A human rival counts as `aiHumanFocus` times nearer |
| Objective arrow | `BendsObjectiveProvider` (the nearest rival) |
| Toasts | 180 hint, 128/129/130 race beats (`DomainRaceToasts`), 30 comeback |
| Generator | `Tools/Build/author_sentry_assets.py` (`--check`) |

## What to watch in the first playtest

- Whether a sentinel's guard (1.5 x the opening radius) is big enough to be worth placing on a gate.
- Whether 40 zaps is about 90 s. At five zaps a second, one well-placed sentinel can take a large share quickly.

## AI (step 3), 2026-12-03

Elemental loop step 3 for the Meerkat's Charge (AI plan step `charge-arcade`), in Yash's session. Mode settings only:
the Meerkat's kit is untouched (`MeerkatSolitonConfig` is not read or changed by the search).

**The judge.** Amoebius headless, the race judge's combat path (`RaceJudge` takes `"mode": "Sentry"` now), four Meerkat
AIs 2v2 (Jade against Ruby), every seat the mode's own warden at one AI level, card start levels (I1 Charge 0, I2-I4
Charge 5, so three sentinels at I1 and six above). `Tools/Compute/evaluators/sentry_judge.py` runs a level x rung
table; `sentry_search.py` scores one set of genes on I1-I4 at once (mean zaps a seat a minute plus half the worst rung)
with the settings overridden in memory. Each seat also reports its petals taken (SILENCE.md section 6) and its standing
sentinels every 5 s.

**What the search found** (Legendary, I1-I4, 180 s matches, seeds 1-2; about 21 candidates):

- **A sentinel stands where the HULL was when it formed the soliton, not where it steers.** Hunting a rival (any lead,
  any range, `aiHoldHeartChance` 0) scored 0-0.02. Holding the heart scored most: every warden converges there, so
  the way-ins of the solitons it forms on the way are on everyone's line.
- **The orbit has a floor.** Points within 20 u of the heart scored no zaps at all: once the hull is that close, the
  steer point is nearer than the autopilot's shortest soliton (`aiBentMinDistance` 120 u), so it forms none and stands
  no sentinel. 80 u 1.09, 110 u 2.5, **150 u 4.6-5.8**, 190 u 3.1, 250 u 1.9, 400 u 0.2.
- Aim error 0 beat 10 and 40 at 150 u (5.84 / 4.60 / 3.09); a 0.4 s retarget beat nothing (3.60 vs 4.60 at 0.8 s).

**The shipped ladder was upside down.** Easy (hold 0.7, aim error 120 round a 60 u point) behaved as a WIDE orbit and
was the strongest level; Legendary (hold 0.25, aim error 10) hunted and scored least. The new ladder:

| Field | Easy | Medium | Hard | Legendary |
|---|---|---|---|---|
| `aiHoldHeartChance` | 0.4 | 0.6 | 0.8 | **1** (was 0.7 / 0.5 / 0.35 / 0.25) |
| `aiHeartAimRadius` (now a ladder; was 60 for all) | 400 | 250 | 190 | **150** |
| `aiAimError` | 120 | 70 | 35 | **0** (was 10) |

The other ladders are unchanged. Hunting stays in the lower levels' mix, so an Easy warden still chases now and then.

**Confirm on fresh seeds (3-4), 240 s, every level x rung, two matches a cell, zaps a seat a minute (matches that
reached 40):**

| Level | I1 | I2 | I3 | I4 | mean | shipped ladder, same seeds (negative control) |
|---|---|---|---|---|---|---|
| Easy | 0.06 | 0.19 | 0.47 | 0.28 | 0.25 (0 of 8) | 0.56 / 3.75 / 3.27 / 3.24 = 2.71 (3 of 8) |
| Medium | 0.50 | 1.37 | 0.97 | 0.28 | 0.78 (0 of 8) | 0.09 / 2.68 / 0.47 / 1.50 = 1.19 (1 of 8) |
| Hard | 0.47 | 2.46 | 2.10 | 0.97 | 1.50 (2 of 8) | 0.66 / 0.37 / 0.56 / 0.53 = 0.53 (0 of 8) |
| Legendary | 2.99 | 7.50 | 1.97 | 6.16 | **4.66** (5 of 8) | 0.56 / 0.87 / 1.31 / 0.28 = **0.76** (0 of 8) |

Legendary rises about 6x; the levels now order Easy < Medium < Hard < Legendary on the mean (the shipped ones ran the
other way). Petals taken a seat a minute follow the zaps (Legendary 0 / 1.11 / 0.25 / 1.01); at I1 (Charge 0) a zap is
0.1 petal and none of them adds up to a whole petal in a match, so petals cannot score I1. Two matches a cell is thin:
single cells swing 2-3x between seeds (Legendary I3 1.97 against 7.23 in the search), so read the means, not a cell.

**Proposals, not applied** (the target and comeback are first estimates; changing them is a design call):

- **Zap target 40 -> about 24.** With the trained wardens, Legendary mirror matches reached 40 in 102-212 s (median
  about 154 s; 3 of 8 still short at 240 s), against the doc's aim of about 90 s. Hard reached it twice in 16 matches,
  Easy and Medium never in 240 s, so a match against a lower AI runs long whatever a human does. At Legendary's team
  rate (two seats, about 9 zaps a minute) 24 is about 2.5 minutes in a mirror; a human who places sentinels on the
  gates should be faster. Measure again with a person in the lobby before changing it.
- **Comeback 0.12** was not measurable here: in a mirror both teams have the same warden, and no match ran a deficit
  long enough to separate a comeback effect from the seed. Unchanged, unjudged.

**Not done.** Not flown in the Unity editor (an editor check against these numbers is on
`Docs/UNITY_VERIFICATION_CHECKLIST.md`). Only 2v2 mirrors were judged; 3-domain and human lobbies were not. The search
was a hand search of about 21 points, not a full optimiser; the plateau is not proven (SILENCE.md section 6 asks for
rounds that stop improving), so this is step 3 `built`, not `done`.

