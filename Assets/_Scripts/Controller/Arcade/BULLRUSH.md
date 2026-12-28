# Bullrush - the Rhino's Charge game

> **2026-12-15, the Rhino rework (rw-rhino-ubcxqh, `R_VesselActions/RHINO_REWORK.md`):** the gore has no speed floor now (RhinoGoreSpeed retired) and counts only at the horn; Charge scales the Energize wave instead. The card copy says so (`author_bullrush_assets.py`). Whether Bullrush is still the Rhino's Charge game, or the wave needs a game of its own, is open for the loop owner.

`GameModes.Bullrush = 121`, hint toast `BullrushHint = 196` (both reserved for it by
`Docs/ElementalLoop/GAME_KIT_ROSTER.md` row 31, 2026-11-15). Generator: `Tools/Build/author_bullrush_assets.py`.

Garrett, 2026-11-15: *"build any missing games ... four games (one for each element is ideal)"*. Bullrush is the
Rhino's Charge game, the roster's "joust on Ramp Spool's top speed".

## The loop, in the Rhino's own terms

The Rhino's Charge ability is the **Gore** (`RhinoGoreBySkimmerEffectSO`, `RHINO_PLOUGH.md` § the 2026-11-12 rework).
Ramming a rival vessel is a scored Strike (`VesselCombatHitByGore`: `hitClass: 5`, `requireFasterThanVictim: 1`,
once per 1.4 s per victim) that knocks the victim's petals loose, and it lands only:

- while the Rhino is **faster than its victim** (so it is a ram the Rhino drives, from behind or head-on at speed,
  never a rival backing into it), and
- while the Rhino is **above the gore speed** (`RhinoGoreSpeed`): 150 u/s at Charge 0, three times the 50 u/s cruise,
  down to 50 u/s at Charge 10.

So a gore at low Charge needs the **Ramp Spool** (Time): the ramp only winds up on a straight line at full throttle,
and turning bleeds it. Charge is how short the wind-up can be. That is the joust: find a rival, get a straight run at
them, arrive faster than they are flying. Each gore is **one point**; the first **domain** to the target (5) wins
(golf-timed, like Jackstraw).

> The roster row said "the plough never touches a hull". That was written before #1927 landed the Gore; the Gore IS a
> speed joust on rival hulls, so this game scores it directly. No platform joust effect was added to the Rhino.

## What is reused, and why

| Piece | From | Why |
|---|---|---|
| Match shape, crystals, hunters | `JackstrawController` (`BullrushController` subclasses it) | The same game: a Strike race on a hull's existing contact hit. Bullrush adds only its opening hint. |
| Rule | a `JackstrawScoringRuleSO` asset (`BullrushScoringRule`) | Pays a Strike `strikePoints` (1), nothing else; the words are the Rhino's. |
| Settings | a `JackstrawSettingsSO` asset (`BullrushSettings`) | Crystals per clearing, the hunters' ladders, with a Rhino's numbers. |
| Arena | Jackstraw's four heap cells, referenced | See below. |
| Scene | cloned from `MinigameJackstraw.unity` | controller, monitor, settings and rule swapped; four Rhino AI templates. |
| Monitor | `BullrushStrikeTurnMonitor : CombatPointTurnMonitorBase` | Reads `EndConditionOverridesSO.GetBullrushGoreTarget()`. |
| Objective arrow | `BendsObjectiveProvider` | The nearest pilot this player may gore. |

**Why Jackstraw's heap.** For a Thresher the heap is a price (every stick its ball breaks costs speed). For a Rhino it
is cover: the plough throws every stick aside at no cost in speed (the Rhino carries no speed-by-prism effect), Carry
breaks the ones it throws into others, and the red-tipped danger sticks still sting. The heap hides rivals, and the
clearings and the runs between them are where a straight wind-up fits. Intensity is the heap's (34 loose sticks; then
jacks, red tips and ironwood; up to 230 sticks and 26 jacks at I4). A Rhino-shaped arena (lanes for the run-up) is the
obvious next step if play shows the heap does not ask the joust's question.

## The AI

`JackstrawHunter`, steering only (the hull's own `RampBoostAIPolicySO` presses the ramp on straights), keyed on each
seat's AI difficulty, never the intensity. The Rhino's numbers: a longer hunt range (it needs the run-up), less lead
(it rams from behind rather than swinging ahead) and a longer overshoot (a gore is a ram through the rival). Silenced
hunters refuel at the clearings' crystals. Nothing presses the plough steer (it has no AI policy yet).

## AI (step 3), 2026-12-27: the judge works, the baseline is measured, nothing is trained yet

Elemental loop step 3 for the Rhino's Charge (AI plan step `charge-arcade`), in Yash's session, on a 4-core 16 GB
cloud machine with a clock of about 35 minutes. Mode settings only: no vessel file is read or changed. **No AI number
was changed**: there was time for the shipped baseline, one seed a rung, and for no candidate.

**The judge.** Amoebius headless, the race judge's strike-duel path with NO C# change: a spec with
`"mode": "Jackstraw"` and `"card": "Assets/_SO_Assets/Games/ArcadeGameBullrush.asset"` launches `MinigameBullrush`,
finds the `BullrushController` (a `JackstrawController`) and reads each seat's `CombatPoints` (one a gore) and petals
taken (SILENCE.md section 6). Four Rhino AIs 2v2 (Jade against Ruby), every seat `JackstrawHunter` at one AI level,
card start levels (read back: I1 Charge 0, I2-I4 Charge 5). `Tools/Compute/evaluators/bullrush_judge.py` runs a level x rung table;
`bullrush_search.py` scores one set of genes on I1-I4 at once (mean gores a seat a minute plus half the worst rung),
the `ai*` fields of `BullrushSettings.asset` overridden in memory. The six ladders (`aiRetargetSeconds`, `aiHuntRange`,
`aiLeadSeconds`, `aiMissRadius`, `aiRefuelWhenSilencedChance`, `aiSilencedPreyFocus`) are indexed by AI level;
`aiOvershoot` is a scalar; `aiHumanFocus` is left alone. The result JSON still names the game "Jackstraw" (the mode
string), with Bullrush's scene, card and settings.

**What a match costs here.** One headless player holds about 10 GB, so one match at a time. Boot to the menu is about
146 s of wall time; a 60 s match is about 28 s more; one match a process is about 183 s. Two things had to be found
first, and both are now in the judge:

- With .NET's default heap limit the player threw `OutOfMemoryException` while loading `Menu_Main`, waited out the
  300 s menu deadline (668 s of wall time) and scored nothing (`scene-not-ready`). The judge now sets
  `DOTNET_GCHeapHardLimitPercent=5A` (90%), `DOTNET_GCConserveMemory=7` and `DOTNET_gcConcurrent=0` unless the caller
  set them; with those the menu is reached at 0.5 s sim.
- Two seeds in one process (to share the boot) ran out of memory on the second match, both times it was tried. The
  judge flies one seed a process unless `BULLRUSH_JUDGE_SEEDS_PER_PROCESS` says otherwise.

**The shipped ladder, Legendary, 60 s matches, seed 1, one match a rung** (none reached the gore target in 60 s):

| Rung | gores by seat (Jade, Ruby, Jade, Ruby) | gores a seat a minute | petals taken a seat a minute |
|---|---|---|---|
| I1 | 1, 0, 0, 0 | 0.25 | 0 |
| I2 | 1, 0, 0, 1 | 0.50 | 0 |
| I3 | 1, 0, 0, 0 | 0.25 | 0 |
| I4 | 1, 0, 1, 0 | 0.50 | 0 |

Composite (mean over I1-I4 plus half the worst rung): 0.375 + 0.125 = **0.50**. One match a rung at one gore a match is a floor measurement, not a
score to compare candidates on: a single gore moves a rung by 0.25. A search needs matches long enough to hold several
gores (180 s or more) and at least two seeds a cell before any difference means anything.

**What the baseline already says.** Legendary hunters land about one gore a minute between FOUR hulls, and no petal
was taken in any match. Either the gores land at too little Charge to take a petal or the 60 s window is too short for
the first one; that is the first thing a longer baseline should settle, because petals are the plan's Charge score.

**The search (started 2026-12-27 on Yash's go-ahead; this table is rewritten after every candidate).**
`Tools/Compute/evaluators/bullrush_campaign.py` runs it and can be restarted at any point: shipped on seeds 1-3 (its
seed-to-seed swing is the bar), the one-gene sweeps with a drop after seed 1, a walk only if something clears the bar,
then a confirm on seeds 101-103 with shipped as the control. Nothing below is a result until the confirm says so.

<!-- bullrush-search:begin -->
**Search, Legendary, 300 s matches or to the gore target** (gores a seat a minute, petals taken a seat a minute in brackets; mean of the seeds flown on all four rungs):

| Candidate | seeds | I1 | I2 | I3 | I4 | composite, per seed | composite, mean |
|---|---|---|---|---|---|---|---|
| shipped | 1, 2, 3 | 0.03 (0.00) | 0.03 (0.00) | 0.00 (0.02) | 0.03 (0.00) | 0.00 / 0.04 / 0.04 | 0.03 |
| aiRetargetSeconds 0.25 | 1, 2, 3 | 0.07 (0.00) | 0.10 (0.00) | 0.07 (0.00) | 0.05 (0.00) | 0.06 / 0.10 / 0.10 | 0.09 |
| aiChargeSeconds 6, aiHuntRange 1700, aiLeadSeconds 0.249, aiMissRadius 6, aiOvershoot 140, aiRefuelWhenSilencedChance 1, aiRetargetSeconds 0.2, aiRunOutDistance 200, aiRunOutSeconds 6, aiSilencedPreyFocus 2 | 1, 2, 3 | 0.05 (0.00) | 0.05 (0.00) | 0.07 (0.00) | 0.05 (0.00) | 0.08 / 0.08 / 0.09 | 0.08 |
| aiOvershoot 250 | 1, 2, 3 | 0.08 (0.00) | 0.05 (0.00) | 0.08 (0.02) | 0.03 (0.00) | 0.05 / 0.10 / 0.09 | 0.08 |
| aiChargeSeconds 4.765, aiHuntRange 1583.8, aiLeadSeconds 0.3, aiMissRadius 6, aiOvershoot 140, aiRefuelWhenSilencedChance 1, aiRetargetSeconds 0.61, aiRunOutDistance 200, aiRunOutSeconds 6, aiSilencedPreyFocus 2 | 1, 2, 3 | 0.05 (0.00) | 0.07 (0.02) | 0.03 (0.00) | 0.05 (0.00) | 0.10 / 0.08 / 0.03 | 0.07 |
| aiChargeSeconds 8.41, aiHuntRange 1919.87, aiLeadSeconds 0.3, aiMissRadius 6, aiOvershoot 140, aiRefuelWhenSilencedChance 0.944, aiRetargetSeconds 0.25, aiRunOutDistance 200, aiRunOutSeconds 6, aiSilencedPreyFocus 2 | 1, 2, 3 | 0.07 (0.00) | 0.07 (0.00) | 0.05 (0.00) | 0.05 (0.00) | 0.06 / 0.09 / 0.05 | 0.07 |
| aiChargeSeconds 6, aiHuntRange 1900.66, aiLeadSeconds 0.3, aiMissRadius 6, aiOvershoot 140, aiRefuelWhenSilencedChance 1, aiRetargetSeconds 0.25, aiRunOutDistance 200, aiRunOutSeconds 6, aiSilencedPreyFocus 2 | 1, 2, 3 | 0.03 (0.00) | 0.07 (0.00) | 0.05 (0.00) | 0.08 (0.00) | 0.09 / 0.06 / 0.05 | 0.07 |
| aiOvershoot 60 | 1, 2, 3 | 0.05 (0.00) | 0.05 (0.00) | 0.05 (0.00) | 0.03 (0.00) | 0.05 / 0.04 / 0.08 | 0.05 |
| aiHuntRange 1000 | 1, 2, 3 | 0.03 (0.00) | 0.05 (0.00) | 0.07 (0.00) | 0.03 (0.00) | 0.04 / 0.04 / 0.09 | 0.05 |
| aiChargeSeconds 11.112, aiHuntRange 1700, aiLeadSeconds 0.3, aiMissRadius 11.135, aiOvershoot 140, aiRefuelWhenSilencedChance 1, aiRetargetSeconds 0.202, aiRunOutDistance 200, aiRunOutSeconds 6, aiSilencedPreyFocus 2 | 1, 2, 3 | 0.05 (0.00) | 0.07 (0.03) | 0.02 (0.00) | 0.05 (0.00) | 0.04 / 0.04 / 0.09 | 0.05 |
| aiRunOutDistance 0 | 1, 2, 3 | 0.07 (0.00) | 0.02 (0.00) | 0.05 (0.00) | 0.05 (0.00) | 0.05 / 0.04 / 0.05 | 0.05 |
| aiHuntRange 2500 | 1, 2, 3 | 0.03 (0.00) | 0.05 (0.00) | 0.03 (0.00) | 0.07 (0.00) | 0.05 / 0.05 / 0.04 | 0.05 |
| aiMissRadius 0 | 1, 2, 3 | 0.05 (0.00) | 0.05 (0.00) | 0.00 (0.00) | 0.07 (0.00) | 0.06 / 0.04 / 0.03 | 0.04 |
| aiChargeSeconds 12 | 1, 2, 3 | 0.07 (0.00) | 0.05 (0.00) | 0.00 (0.00) | 0.03 (0.00) | 0.04 / 0.04 / 0.04 | 0.04 |
| aiLeadSeconds 0 | 1, 2, 3 | 0.02 (0.00) | 0.05 (0.02) | 0.05 (0.00) | 0.03 (0.03) | 0.05 / 0.03 / 0.04 | 0.04 |
| aiRunOutDistance 500 | 1 | 0.00 (0.00) | 0.00 (0.00) | 0.10 (0.00) | 0.00 (0.00) | 0.03 | 0.03 |
| aiRunOutDistance 900, aiRunOutSeconds 14 | 1 | 0.10 (0.00) | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.00) | 0.03 | 0.03 |
| aiChargeSeconds 3 | 1 | 0.05 (0.00) | 0.00 (0.00) | 0.00 (0.00) | 0.05 (0.00) | 0.03 | 0.03 |
| aiLeadSeconds 0.8 | 1, 2, 3 | 0.00 (0.00) | 0.03 (0.00) | 0.03 (0.00) | 0.03 (0.03) | 0.04 / 0.01 / 0.03 | 0.03 |
| aiRetargetSeconds 1 | 1 | 0.10 (0.00) | 0.00 (0.00) | 0.00 (0.00) | 0.00 (0.00) | 0.03 | 0.03 |
| aiChargeSeconds 6, aiHuntRange 1700, aiLeadSeconds 0.226, aiMissRadius 6, aiOvershoot 140, aiRefuelWhenSilencedChance 1, aiRetargetSeconds 0.2, aiRunOutDistance 200, aiRunOutSeconds 6, aiSilencedPreyFocus 2 | 1 | 0.05 (0.00) | 0.00 (0.00) | 0.00 (0.00) | 0.05 (0.00) | 0.03 | 0.03 |

Shipped's seed-to-seed swing on the composite: **0.04** (3 seeds). A candidate flown on one seed only was not above shipped's mean on that seed and was dropped.

**Confirm on fresh seeds, shipped as the control** (gores a seat a minute, petals taken a seat a minute in brackets; mean of the seeds flown on all four rungs):

| Candidate | seeds | I1 | I2 | I3 | I4 | composite, per seed | composite, mean |
|---|---|---|---|---|---|---|---|
| shipped | 101, 102, 103 | 0.03 (0.00) | 0.08 (0.02) | 0.00 (0.00) | 0.05 (0.02) | 0.03 / 0.05 / 0.05 | 0.04 |
| aiRetargetSeconds 0.25 | 101, 102, 103 | 0.07 (0.00) | 0.07 (0.00) | 0.08 (0.00) | 0.02 (0.00) | 0.04 / 0.06 / 0.10 | 0.07 |

236 matches scored; 0 reached the gore target.
<!-- bullrush-search:end -->

**To continue on a bigger machine** (32 GB or more lets `REGATTA_JUDGE_WORKERS` rise by one a 10 GB):

    export DOTNET_ROOT=$HOME/.dotnet10 PATH=$HOME/.dotnet10:$PATH REGATTA_JUDGE_BIN=/tmp/judge-bin REGATTA_JUDGE_WORKERS=1
    python3 Tools/Compute/evaluators/bullrush_judge.py --levels Legendary --seeds 1,2 --limit 180 --out base.json
    python3 Tools/Compute/evaluators/bullrush_search.py --candidates sweeps.json --log s.jsonl --seeds 1,2 --limit 180
    python3 Tools/Compute/evaluators/bullrush_search.py --walk 12 --log s.jsonl --seeds 1,2 --limit 180
    python3 Tools/Compute/evaluators/bullrush_search.py --report s.jsonl

`sweeps.json` is a list of gene objects (start with `{}` = shipped). The one-gene sweeps to fly first, from reading
`JackstrawHunter`: `aiMissRadius` 0 (Legendary aims 6 u wide of the hull), `aiOvershoot` 60 / 250 (how far through the
rival the ram is aimed), `aiLeadSeconds` 0 / 0.8, `aiRetargetSeconds` 0.25 / 1.0, `aiHuntRange` 1000 / 2500. A winner
is written through `Tools/Build/author_bullrush_assets.py` (the `LADDERS` table, index 3) and its `--check`, on fresh
seeds against shipped, and only when it beats the seed-to-seed swing.

**Not done.** No candidate was flown, so no search, no confirm and no winner: the AI is the shipped one. Easy, Medium
and Hard were not flown, so the order of the levels is not known. Only seed 1, 60 s, 2v2 mirrors; no human lobby, no
3-domain lobby. Not flown in the Unity editor (`Docs/UNITY_VERIFICATION_CHECKLIST.md`). Rhino Charge step 3 stays
where it was on the loop board.

## Platform rows it added

`GameModes.Bullrush`, `GameToastSituation.BullrushHint`, `EndConditionOverridesSO.bullrushGoreTarget` (+ Build twin,
getter, `TryGetAuthoredTurnTarget`, live/build rows, window rows), `MiniGameHUD` objective row,
`author_preview_spawns.SCENE_FOR_MODE`, the card on the Arcade grid, always unlocked, the build scene list, the toast
and preview libraries.

## Verification status

Authored headless, **not yet run in the editor**. Nothing in Unity has seen it: open it from the Arcade grid, check a
gore at cruise does not score at Charge 0 and does at Charge 10, and that the AI winds up before it rams.
