# Pod Hunt (`GameModes.PodHunt = 99`)

The Orca's **CHARGE** game (the game kit roster, `Docs/ElementalLoop/GAME_KIT_ROSTER.md` row 9, built 2026-11-15 on
Garrett's "make all the missing games you can"): a pod of crewed hulls hunting each other through the Boneyard's
wreckage. Every **blast** that reaches a rival hull is one point: a gunner's missile (direct, blast or shockwave) or
the bomb's burst. The guns score nothing; they break the cover a rival hides behind. The first **domain** to the
target wins, golf-timed.

| | |
|---|---|
| Scene | `Assets/_Scenes/Multiplayer Scenes/MinigamePodHunt.unity` (cloned from `MinigameKelpwood.unity`) |
| Controller | `PodHuntController : MultiplayerDomainGamesController` |
| AI | the crew's own gunners (`OrcaCrewAI`), plus `OrcaArcadeHelm` (goal Hunt), which only steers |
| Metric | `ScoringMetric.CombatPoints` (8), reused. The genre badge reads Charge through `ModeGenre`'s metric fallback |
| Rule | `PodHuntScoringRuleSO`: MissileDirect, MissileBlast and MissileShockwave pay **1**, every other class **0** (an exhaustive switch, Dog Fight's reason) |
| Turn monitor | `PodHuntBlastTurnMonitor : CombatPointTurnMonitorBase` |
| Target | `EndConditionOverridesSO.podHuntBlastTarget` (**15**, a first cut: nobody has played it yet) |
| Comeback | rate **0.3**: a quarter behind (3.75 blasts) buys 1.1 element levels |
| Arena | the Boneyard's four cells, REFERENCED (Salvo's and Dog Fight's arena): wreckage inside r 520, no nucleus |
| Spawn | ring floor 700 at every rung (Salvo's), outside the wreck and inside the AI's ~720 u missile reach |
| Omni crystals | the scene's `NetworkCrystalManager`: 4 / 3 / 3 / 2 in a 420 u ball. An omni crystal reloads every gunner seat (`OrcaCrew.OnOmniCrystal`) |
| Objective arrow | `BendsObjectiveProvider`: the nearest rival pilot |
| Toasts | 128-130 (shared race beats via `DomainRaceToasts`), 174 (the hint, new), 30 (comeback) |
| Settings | `PodHuntSettings.asset` (`OrcaArcadeSettingsSO`, shared by the three Orca games) |
| Generator | `Tools/Build/author_pod_hunt_assets.py` (`--check`), on `orca_games_common.py` |
| Card art | `Assets/_Graphics/ARCADE/CardBackgrounds/PodHunt.png` (`/cardart`: the Boneyard environment at intensity 2) |

## The loop, in the Orca's own terms

The Orca is four seats on one hull (`ORCA_CREW.md`): the helm flies and raises the danger shield, the sniper and
the fast gun are guns, and the bomb seat throws the bomb. Each gunner seat carries a magazine of missiles. A missile
flown into a hull is a point. So is the bomb's burst when it catches one. The game is getting a missile to the far
side of the wreck while yours are coming back at you: break their cover with the guns, take an omni crystal to
reload all three seats at once, and raise the shield when a missile locks you.

Intensity is the Boneyard's own ladder (9,043 prisms of wreckage at I1 to 34,654 at I4, with more danger traps), and
the omni crystals thin from four to two.

## AI

Nothing about how an Orca fights changes. The crew's AI already aims, fires and flies missiles at hulls, prisms and
crystals. What the mode adds is the **helm**: `OrcaArcadeHelm` sets each AI hull's steering target through
`AIPilot.SetExternalTargetProvider` (Corona's shape). In Hunt it stands the hull off its cheapest rival (closest, a
human weighted by `aiHumanFocus`), swung 35 degrees to one side, at the rung's `aiStandoff`; when every magazine is
under `aiRefuelBelowMissiles` it flies to the nearest omni crystal instead. Its ladders key on the seat's AI
difficulty, never the intensity.

## AI (step 3), 2026-12-28: the refuel threshold is a per-level ladder; Pod Hunt is 1, 1, 1, 2 (written, not promoted)

Elemental loop step 3 for the Orca's Charge (AI plan step `charge-arcade`), in Yash's session. Mode settings only: no
Orca file is read or changed by the search. **One change is written:** `aiRefuelBelowMissiles` is now a ladder by AI
level (Easy, Medium, Hard, Legendary) in `OrcaArcadeSettingsSO`, read by `OrcaArcadeHelm` like the other `ai*` ladders.
Pod Hunt holds 1, 1, 1, 2 (`author_pod_hunt_assets.AI_LADDERS`); Depth Charge and Ice Shelf hold 1 on every level, the
number they had, so they fly as before (not flown; their assets differ only in the field's shape). Step 3 is not
marked `built`: promotion is Yash's.

**The judge.** Amoebius headless, the race judge's combat path (`"mode": "PodHunt"`), four Orcas 2v2 (Jade against
Ruby), every seat the mode's own helm at one AI level. `podhunt_judge.py` now passes the AI level (`--difficulty`,
`"difficulty"` in the spec, as `sentry_judge.py` does; the default is still Legendary).
`Tools/Compute/evaluators/podhunt_search.py` (new, in the shape of `sentry_search.py`) scores one set of genes on
I1-I4 at once: blasts (CombatPoints) a seat a minute, fitness = the mean over the rungs + half the worst rung; it also
logs petals taken a seat a minute (SILENCE.md section 6) and the time to win. A ladder gene (`aiRetargetSeconds`,
`aiScanRange`, `aiStandoff`, `aiLeadSeconds`) is written to all four indices in memory; `aiRefuelBelowMissiles`,
`aiShelfLoopRadius` and `aiShelfLoopPoints` are scalars; `aiHumanFocus` is left alone. `{}` is the shipped asset. Every
match is appended to the log as it lands.

**The shipped baseline** (Legendary, Orcas 2v2, seed 1, 120 s matches, one process a match, with
`DOTNET_GCHeapHardLimitPercent=5A DOTNET_GCConserveMemory=7 DOTNET_gcConcurrent=0`, the settings a sibling session
found; no out-of-memory, menu at about 175 s wall, 258-319 s wall a match):

| Rung | Outcome | Blasts by seat (Jade, Ruby, Jade, Ruby) | Blasts a seat a minute | Petals a seat a minute |
|---|---|---|---|---|
| I1 | no winner in 120 s | 0, 0, 0, 1 | 0.125 | 0 |
| I2 | no winner in 120 s | 1, 4, 1, 1 | 0.875 | 0 |
| I3 | no winner in 120 s | 0, 3, 0, 1 | 0.5 | 0 |
| I4 | no winner in 120 s | 0, 0, 1, 0 | 0.125 | 0 |

Fitness 0.469 (mean 0.406 + half the worst rung 0.125). At these rates a domain needs far longer than 120 s to reach
the target of 15, so no time to win is measured, and the AI helms take no petals at all. One seed: the seed-to-seed
swing is not known.

**The search, 300 s matches, three seeds a candidate** (Yash's go-ahead, 2026-12-27; Legendary, Orcas 2v2, seeds
1-3, one process a match; a candidate under shipped after its first seed is dropped; this table is rewritten after
every candidate, by the search itself):

<!-- podhunt-search-table:start -->
| Candidate | Seeds | Match | Composite (by seed) | Blasts a seat a minute I1 / I2 / I3 / I4 | Petals a seat a minute I1 / I2 / I3 / I4 | Won (s) |
|---|---|---|---|---|---|---|
| `aiRefuelBelowMissiles` 1 | 1, 2, 3 | 300 s | **0.983** (0.787, 1.188, 0.925) | 0.683 / 0.85 / 0.55 / 0.75 | 0.017 / 0.017 / 0.067 / 0.083 | none |
| `aiRefuelBelowMissiles` 1, `aiScanRange` 2000 | 1, 2, 3 | 300 s | **0.858** (0.938, 0.675, 0.688) | 0.667 / 0.6 / 0.517 / 0.617 | 0.1 / 0.05 / 0.0 / 0.05 | none |
| `aiRefuelBelowMissiles` 1, `aiStandoff` 120 | 1, 2, 3 | 300 s | **0.853** (0.938, 0.909, 0.712) | 1.028 / 0.65 / 0.367 / 0.633 | 0.04 / 0.017 / 0.1 / 0.067 | I1 278, 213 |
| `aiRefuelBelowMissiles` 1, `aiRetargetSeconds` 0.4 | 1, 2, 3 | 300 s | **0.988** (1.213, 0.837, 0.688) | 1.092 / 0.808 / 0.5 / 0.55 | 0.085 / 0.033 / 0.033 / 0.083 | I1 294; I2 293 |
| `aiRefuelBelowMissiles` 1, `aiRetargetSeconds` 1.6 | 1, 2, 3 | 300 s | **1.079** (1.035, 1.367, 0.725) | 0.717 / 0.606 / 0.85 / 0.93 | 0.0 / 0.067 / 0.0 / 0.195 | I2 294; I4 268 |
| `aiLeadSeconds` 0.2, `aiRefuelBelowMissiles` 1 | 1, 2, 3 | 300 s | **0.895** (0.938, 0.698, 0.825) | 0.73 / 0.633 / 0.533 / 0.617 | 0.017 / 0.05 / 0.05 / 0.05 | I1 271 |
| `aiLeadSeconds` 1.2, `aiRefuelBelowMissiles` 1 (dropped after its first seed) | 1 | 300 s | **0.75** (0.75) | 0.55 / 0.6 / 0.65 / 0.4 | 0.0 / 0.0 / 0.0 / 0.15 | none |
| `aiRefuelBelowMissiles` 2 | 1, 2, 3 | 300 s | **2.868** (2.486, 2.196, 3.027) | 2.786 / 2.004 / 1.913 / 1.589 | 0.0 / 0.036 / 0.031 / 0.063 | I1 299, 146, 49; I2 60, 206, 278; I3 164, 195, 223; I4 267, 168 |
| `aiRefuelBelowMissiles` 1, `aiShelfLoopRadius` 100 | 1, 2, 3 | 300 s | **0.887** (1.223, 0.612, 0.575) | 0.731 / 0.767 / 0.483 / 0.6 | 0.054 / 0.1 / 0.05 / 0.067 | I1 269 |
| `aiRefuelBelowMissiles` 2 | 101, 102, 103 | 300 s | **2.711** (2.87, 2.935, 1.905) | 1.55 / 2.349 / 1.799 / 2.046 | 0.0 / 0.0 / 0.053 / 0.042 | I1 160, 229, 199; I2 101, 102, 161; I3 188, 138; I4 154, 237, 112 |
| `aiRefuelBelowMissiles` 1 | 101, 102, 103 | 300 s | **0.79** (0.713, 0.656, 0.875) | 0.583 / 0.725 / 0.55 / 0.433 | 0.017 / 0.0 / 0.017 / 0.017 | I2 279 |
| `aiRefuelBelowMissiles` 3 | 1, 2, 3 | 300 s | **3.189** (4.006, 2.651, 2.909) | 2.424 / 2.988 / 1.735 / 2.137 | 0.0 / 0.0 / 0.135 / 0.036 | I1 117, 156, 109; I2 67, 127, 108; I3 131, 210, 250; I4 118, 178, 278 |
| `aiRefuelBelowMissiles` 3 | 101, 102, 103 | 300 s | **4.021** (3.672, 3.428, 4.33) | 2.221 / 3.756 / 3.737 / 2.123 | 0.056 / 0.062 / 0.0 / 0.041 | I1 112, 178, 146; I2 38, 161, 122; I3 80, 48, 81; I4 245, 126, 124 |
| `aiRefuelBelowMissiles` 2, `aiRetargetSeconds` 1.6 | 1, 2, 3 | 300 s | **3.446** (2.258, 3.999, 3.341) | 4.116 / 2.002 / 2.268 / 1.799 | 0.0 / 0.017 / 0.023 / 0.017 | I1 122, 68, 35; I2 140, 109; I3 222, 187, 80; I4 106 |
| `aiRefuelBelowMissiles` 2, `aiStandoff` 120 | 1, 2, 3 | 300 s | **3.451** (3.522, 3.127, 3.143) | 3.089 / 2.886 / 1.906 / 2.113 | 0.0 / 0.021 / 0.038 / 0.083 | I1 89, 115, 106; I2 233, 121, 74; I3 140, 234, 266; I4 125, 164, 232 |
| `aiRefuelBelowMissiles` 1, `aiShelfLoopRadius` 260 (dropped after its first seed) | 1 | 300 s | **0.65** (0.65) | 0.9 / 0.65 / 0.2 / 0.45 | 0.0 / 0.05 / 0.0 / 0.0 | none |
| `aiRefuelBelowMissiles` 1, `aiShelfLoopPoints` 4 (dropped after its first seed) | 1 | 300 s | **0.55** (0.55) | 0.6 / 0.25 / 0.5 / 0.35 | 0.05 / 0.05 / 0.05 / 0.0 | none |
| `aiRefuelBelowMissiles` 1, `aiShelfLoopPoints` 9 | 1, 2, 3 | 300 s | **1.012** (0.925, 0.812, 1.025) | 0.733 / 0.75 / 0.667 / 0.633 | 0.15 / 0.0 / 0.083 / 0.067 | none |
| `aiRefuelBelowMissiles` 1, `aiScanRange` 600 | 1, 2, 3 | 300 s | **0.887** (0.953, 0.762, 0.822) | 0.946 / 0.833 / 0.72 / 0.35 | 0.033 / 0.067 / 0.033 / 0.0 | I1 184; I3 283 |
| `aiRefuelBelowMissiles` 1, `aiStandoff` 240 | 1, 2, 3 | 300 s | **0.696** (0.412, 0.762, 0.862) | 0.567 / 0.5 / 0.383 / 0.567 | 0.017 / 0.0 / 0.017 / 0.067 | none |
<!-- podhunt-search-table:end -->

**What the 300 s baseline shows (shipped, Legendary, seeds 1, 2, 3).** Composite by seed 0.79, 1.19 and 0.93: the
seed-to-seed swing is 0.40 (lowest to highest; standard deviation 0.20), on a three-seed composite of 0.98. That swing
is the bar a candidate must clear. No match reached the target of 15, so no time to win exists. Blasts keep landing
after the opening: on seed 1 the 300 s rate is at or above the 120 s rate on three rungs of four (from match totals;
the log holds no time for each blast).

**Why most blasts take no petal.** Petals are taken, but rarely: 11 petals over the twelve matches against 170 blasts.
A scoring blast does drain its victim (`CombatHitDrain.Apply`), and the petal ledger counts only what the victim
holds. Every hull starts Pod Hunt at level 0 in all four elements (the card has no starting-elements table and the
judge starts hulls the same way), so a victim has a petal to lose only after it has collected crystals. That is the
game's own rule and nothing here changes it.

**The confirm, fresh seeds 101, 102, 103 (Legendary, 300 s).** `aiRefuelBelowMissiles` 2 (shipped 1) scores a
composite of 2.711 against the shipped control's 0.790 on the same seeds: a margin of 1.92 against the bar of 0.40,
with every rung higher (1.55 / 2.35 / 1.80 / 2.05 against 0.58 / 0.73 / 0.55 / 0.43) and 11 matches of 12 reaching
the target of 15 (shipped: 1 of 12). Both rows are in the table above. `aiRefuelBelowMissiles` 3 scores 3.189 on
seeds 1, 2, 3 against 2's 2.868 (inside the swing) and 4.021 on seeds 101, 102, 103 against 2's 2.711 (outside it).
So 3 may be better than 2 at Legendary, but it has had no level-order check and is not written.

**The level-order check with one number for every level (before the ladder).** `aiRefuelBelowMissiles` was one number for all four AI levels,
so the same change was flown at Easy, Medium and Hard (I2 and I4, seeds 1 and 2, 300 s; Legendary is the same cells
from the search). Blasts a seat a minute, I2 / I4, then their mean:

| AI level | Shipped (1) | With 2 |
|---|---|---|
| Easy | 0.60 / 0.40, mean 0.50 | 1.63 / 1.08, mean 1.35 |
| Medium | 0.73 / 0.45, mean 0.59 | 2.10 / 1.98, mean 2.04 |
| Hard | 0.50 / 0.71, mean 0.61 | 2.17 / 1.73, mean 1.95 |
| Legendary | 0.93 / 0.78, mean 0.85 | 2.52 / 1.14, mean 1.83 |

Shipped keeps the order Easy < Medium < Hard < Legendary. With 2 the order does not hold (Medium, Hard and Legendary
are level, two seeds), and Easy with 2 (1.35) is well above shipped Legendary (0.85): every level becomes stronger
than today's hardest. One number for every level therefore could not be written.

**The ladder, flown from the real asset (no override).** Yash chose a ladder for the field. With
`PodHuntSettings.asset` holding 1, 1, 1, 2 and the player rebuilt from commit `bb15fb4a6c8`, the same cells again
(I2 and I4, seeds 1 and 2, 300 s). Blasts a seat a minute, I2 / I4, then their mean:

| AI level | Refuel below | Ladder in the asset | Matches reaching 15 |
|---|---|---|---|
| Easy | 1 | 0.40 / 0.35, mean 0.38 | 0 of 4 |
| Medium | 1 | 0.58 / 0.28, mean 0.43 | 0 of 4 |
| Hard | 1 | 0.85 / 0.48, mean 0.66 | 0 of 4 |
| Legendary | 2 | 1.81 / 1.79, mean 1.80 | 3 of 4 |

The order Easy < Medium < Hard < Legendary holds on the mean and on I2. On I4 alone Easy (0.35) is above Medium
(0.28): three blasts over two matches, inside the seed swing. Easy, Medium and Hard are at the shipped level and
Legendary is where 2 put it (1.83 with the override). The same seed does not give the same match twice (Easy here
0.38, in the earlier flight 0.50), so these are two-seed readings, not exact repeats.

**The first three runs, before those settings** (a 4-core, 16 GB cloud machine, one player process at a time, engine built from this branch):

| Run | Rung | Seed | Result | Wall |
|---|---|---|---|---|
| shipped, Legendary | I1 | 1 | no result: `OutOfMemoryException` in `SceneInstantiator` while loading `Menu_Main`; the judge then waited its 300 s of game time for a menu (582 s wall) and the process hit the 600 s limit | 600 s |
| shipped, Legendary | I2 | 1 | no result: the process held 10.6 GB, never got past `Authentication` to `Menu_Main` in 600 s | 600 s |
| shipped, Legendary, `--limit 600` | I2 | 1 | `scene-not-ready`: out of memory loading `Menu_Main` (menu at 300 s of game time, 657 s wall), out of memory again loading `MinigamePodHunt`; the match never started | 677 s |

A longer process limit alone does not fix it on 16 GB: the third run had the time and still ran out of memory.

None of these three reached the match. The player builds in under a minute; it is the menu load that
does not fit this machine (the process alone takes 10.6 GB of the 16 GB, with no swap).

**The likely cause, measured by the parent session, not here:** on today's `Ys-work` the menu load parses the whole
fauna and cell catalogue (lifeform assets went from 261 on 2026-12-19 to 3,337; about 2.2 GB of YAML), so the player
does not reach the menu inside the judge's per-process limit (240 + 2 x `--limit` seconds). It is not Pod Hunt. Until
that load is cut, give the process time with `--limit 600` (1,440 s a process).

**Two candidates worth flying first, from reading `OrcaArcadeHelm`** (not measured):

- `aiScanRange` 2000: with no rival inside the scan range `StandOff` steers to the centre and the hull hunts nobody,
  so a longer range at I3-I4 (bigger cells) should keep the helm on a rival.
- `aiStandoff` 120 (shipped Legendary 170): the helm circles its rival at this range, swung 35 degrees; closer is a
  shorter missile flight. The Raid goal uses half of it, so watch that too.

**To continue** (more memory helps; one process at a time on 16 GB) (the search starts from the shipped numbers):

```
export DOTNET_ROOT=$HOME/.dotnet10 PATH=$HOME/.dotnet10:$PATH REGATTA_JUDGE_BIN=/tmp/judge-bin REGATTA_JUDGE_WORKERS=1
export DOTNET_GCHeapHardLimitPercent=5A DOTNET_GCConserveMemory=7 DOTNET_gcConcurrent=0
echo '[{}, {"aiScanRange": 2000}, {"aiStandoff": 120}, {"aiScanRange": 2000, "aiStandoff": 120}]' > c.json
python3 Tools/Compute/evaluators/podhunt_search.py --candidates c.json --log s.jsonl --seeds 1,2 --limit 600
python3 Tools/Compute/evaluators/podhunt_search.py --walk 12 --log s.jsonl --seeds 1,2 --limit 600
python3 Tools/Compute/evaluators/podhunt_search.py --report s.jsonl
```

**Not done**

- Not promoted: no `elemental_loop.py set`, step 3 is not marked `built`.
- The level-order check is two seeds on two rungs (I2, I4); I1 and I3 below Legendary were not flown.
- `aiRefuelBelowMissiles` 3 at Legendary, and 2 with `aiRetargetSeconds` 1.6 (3.446) or `aiStandoff` 120 (3.451) on
  seeds 1, 2, 3, score above 2. None has both a fresh-seed confirm and a level-order check, so none replaces the ladder.
- The one-setting sweeps at refuel 1 are complete: none beats the shipped 0.983 by the swing of 0.40 (`aiScanRange` 600
  0.887 with its lost match reflown, `aiStandoff` 240 0.696). Only the refuel number moved the score.
- Every table row names its refuel number: `aiRefuelBelowMissiles` 1 alone is the setting shipped before the ladder.
- Why 2 helps is read, not measured: the helm refuels only when every magazine is under the number, so at 1 a hull
  flies on with empty or near-empty magazines. No per-blast or per-reload times are logged.
- The random walk (`--walk`) was run by hand from 2 for two steps only.
- Depth Charge and Ice Shelf were not flown: their values are unchanged (1 on every level).
- The out-of-memory failure in `SceneInstantiator` on `Menu_Main` is not diagnosed (the three heap settings avoid it).
- Not opened in Unity: four checks are in `Docs/UNITY_VERIFICATION_CHECKLIST.md`.

## Platform changes (all additive)

- `GameModes.PodHunt = 99` and `GameToastSituation.PodHuntHint = 174`, the ids the game kit roster reserved;
  `EnumIntegrityTests` counts all three Orca modes.
- `EndConditionOverridesSO.podHuntBlastTarget` (+ `Build` twin, getter, `TryGetAuthoredTurnTarget` row, the three
  build-value rows) and its row in the End Game Conditions window.
- `MiniGameHUD`: Pod Hunt reuses `BendsObjectiveProvider`.

## Verification status

Authored headless; **not yet run in the Unity editor**. See the PR and `Docs/UNITY_VERIFICATION_CHECKLIST.md` for
what ran offline and the hand tests.

## Known limitations

- **The AI helm raises its shield only against an incoming missile** (the crew AI's own rule). A mode cannot change
  that without changing the vessel; a coach hook for it is the Orca owner's call.
- Whether a client's Orca crew fires its own seats was not checked in a networked match.
- The target (15) and the comeback rate are first cuts. Nothing measures blasts per minute yet.
