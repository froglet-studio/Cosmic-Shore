# Bullrush - the Rhino's Charge game

> **2026-12-15, the Rhino rework (rw-rhino-ubcxqh, `R_VesselActions/RHINO_REWORK.md`):** the gore has no speed floor now (RhinoGoreSpeed retired) and counts only at the horn; Charge scales the Energize wave instead. The card copy says so (`author_bullrush_assets.py`). Whether Bullrush is still the Rhino's Charge game, or the wave needs a game of its own, is open for the loop owner.

`GameModes.Bullrush = 121`, hint toast `BullrushHint = 196` (both reserved for it by
`Docs/ElementalLoop/GAME_KIT_ROSTER.md` row 31, 2026-11-15). Generator: `Tools/Build/author_bullrush_assets.py`.

Garrett, 2026-11-15: *"build any missing games ... four games (one for each element is ideal)"*. Bullrush is the
Rhino's Charge game, the roster's "joust on Ramp Spool's top speed".

## The loop, in the Rhino's own terms

The Rhino's Charge ability is the **Gore** (`RhinoGoreBySkimmerEffectSO`; since the 2026-12-15 rework the horn gore
of `RHINO_REWORK.md` section 4). Ramming a rival vessel is a scored Strike (`VesselCombatHitByGore`: `hitClass: 5`,
`requireFasterThanVictim: 1`, once per 1.4 s per victim) that knocks the victim's petals loose, and it lands only:

- while the Rhino is **faster than its victim** (strictly: two hulls at the same speed do not gore each other), and
- **at the horn**: the rival is ahead of the hull and within 20 u (`hornReach`) of the horn tip.

There is no gore speed any more (`RhinoGoreSpeed` is retired; until 2026-12-15 a gore needed 150 u/s at Charge 0 down
to 50 u/s at Charge 10, wound up on the Ramp Spool), so a gore scores at Charge 0. The Rhino's speed is a set-and-hold
throttle now, up to 1400 u/s, and Charge scales the Energize wave. The joust is what is left of the rule: get the horn
onto a rival while flying faster than they are. Each gore is **one point**; the first **domain** to the target (5)
wins (golf-timed, like Jackstraw).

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

`JackstrawHunter`, keyed on each seat's AI difficulty, never the intensity. It steers, and in Bullrush it also sets
the Rhino's throttle (`aiGovernsThrottle`, on in `BullrushSettings.asset` only; the Thresher's Jackstraw and the
Swordfish's Riposte never write it): `aiTurnThrottle` (0.2, about 280 u/s) while it turns, runs out, refuels or has
no rival, and `aiChargeThrottle` (1.0) once the nose is within `aiChargeAlignDegrees` (15) of its run point on a
charge, so it arrives faster than a prey that is turning. The throttle is one setting for every AI level: difficulty
edits what the hunter believes (the ladders), never its throttle. The Rhino's other numbers: a longer hunt range, less
lead (it rams from behind rather than swinging ahead) and a longer overshoot (a gore is a ram through the rival).
Silenced hunters refuel at the clearings' crystals. Nothing presses Rush.

## The throttle hunter (2026-12-28): confirm

<!-- bullrush-throttle:begin -->
**Confirm, 300 s matches or to the gore target (5), four Rhinos 2v2** (gores a seat a minute, petals taken a seat a
minute in brackets; composite = mean of the four rungs plus half the worst). "Full throttle (control)" is this build
with `aiGovernsThrottle` off in memory: the hunter as it shipped. Done, 48 matches of 300 s. Verdict: the fix counts. Gores keep landing after second 30 (133 of 173 at Legendary; the full-throttle control lands 0 of 11 after it), the composite beats the control by far more than the 0.04 swing (0.74 on seeds 1-3 against shipped 0.03; 1.05 against 0.05 on the fresh seeds) and no rung is lost. The levels hold their order on the I2 and I4 mean (0.05 < 0.15 < 0.18 < 0.72) and on I4 alone; on I2 alone Hard (0.07) reads below Easy (0.10) and Medium (0.12), a gap of the swing's size on two seeds, so the lower three levels are not told apart there. The lower levels are held back by the existing belief ladders, not by the throttle: every level uses the same throttle numbers. Legendary matches now end at the 5-gore target after a median 157-188 s, the shortest at 85 s: a person has to judge that length in Unity.

| AI | seeds | I1 | I2 | I3 | I4 | gores by second 30 / after | matches ended at the target | composite, per seed | composite, mean |
|---|---|---|---|---|---|---|---|---|---|
| throttle hunter | 1, 2, 3 | 0.58 (0.02) | 0.51 (0.28) | 0.58 (0.53) | 0.74 (0.55) | 20 / 63 | 10 of 12, median 188 s | 0.57 / 0.92 / 0.74 | 0.74 |
| throttle hunter | 101, 102, 103 | 0.73 (0.03) | 0.99 (0.58) | 0.71 (0.51) | 0.67 (0.51) | 20 / 70 | 12 of 12, median 157 s | 0.97 / 1.21 / 0.96 | 1.05 |
| full throttle (control) | 101, 102, 103 | 0.07 (0.00) | 0.03 (0.00) | 0.03 (0.00) | 0.05 (0.00) | 11 / 0 | 0 of 12 | 0.04 / 0.06 / 0.04 | 0.05 |

**The levels, I2 and I4, seeds 1 and 2:**

| level | I2 gores a seat a minute (petals) | I4 | mean | gores by 30 s / after | ended |
|---|---|---|---|---|---|
| Easy | 0.10 (0.07) | 0.00 (0.05) | 0.05 | 2 / 2 | 0 of 4 |
| Medium | 0.12 (0.15) | 0.17 (0.17) | 0.15 | 2 / 10 | 0 of 4 |
| Hard | 0.07 (0.12) | 0.29 (0.23) | 0.18 | 2 / 11 | 1 of 4, median 249 s |
| Legendary | 0.66 (0.37) | 0.78 (0.64) | 0.72 | 8 / 22 | 4 of 4, median 181 s |

48 matches scored so far.
<!-- bullrush-throttle:end -->

**Flown beside it, because the change touches the Rhino and the shared hunter** (the judge does not repeat run to
run, so each "before" was flown twice):

| check | unchanged build, run 1 | unchanged build, run 2 | changed build |
|---|---|---|---|
| Headlong (the Rhino's Time game) I2 seed 1, shipped Rhino AI, 300 s | 8 of 40 gates, 387 prism hits | 8 of 40, 423 | 8 of 40, 423 (gate times identical to run 2) |
| Jackstraw Legendary, seeds 1-3, strikes a seat a minute, I2 / I4 | 5.29 / 3.05 | 5.48 / 3.78 | 4.59 / 3.79 |

The changed build sits inside the spread of the two unchanged runs on I4 and 0.7 below them on I2; Jackstraw's
settings leave `aiGovernsThrottle` off and its Thresher never reads the channel, so no code path differs.

**Not done.** Jackstraw was flown on I2 and I4 only, not all four rungs. The throttle numbers are single values, not
per-level ladders: the levels already separate on the belief ladders, and a throttle ladder would make difficulty
change the stick, which the vessel-AI rules forbid. Nothing was compiled or flown in Unity and the new edit-mode
tests were not run (`Docs/UNITY_VERIFICATION_CHECKLIST.md`). No loop sign-off was written: promotion is Yash's.

## Why the AI stops goring (2026-12-28, diagnosis): the hull is pinned at 1400 u/s, and the hunter cannot slow it

Yash's session, branch `claude/ai-bullrush-hunter-1228`, AI plan step `charge-arcade`. **Nothing in the game was
changed**: the cause is in the Rhino's own kit, not in the hunter, so this stops at the diagnosis.

**The cause.** Since the 2026-12-15 rework the Rhino has a set-and-hold throttle and no ramp. The vessel pins every
AI at full throttle (`RhinoVesselTransformer.cs` lines 146-150: "An AI or the autopilot: full throttle"), and top speed
is 1400 u/s (line 34) in a heap 680 u across. `JackstrawHunter` only hands `AIPilot` a point to fly at, so it cannot
slow the hull. The hunter and `BullrushSettings.asset` were written for a 50 u/s cruise with a ramp wind-up, which the
Rhino no longer has (`RHINO_REWORK.md` section 8, order 6, open: "the AI flies full throttle and never rushes until
its genes are rewritten").

**Measured.** Three traced 300 s matches, Legendary, four Rhinos 2v2, shipped settings: I2 seed 1, I1 seed 1, I4
seed 2. Every seat sampled each 0.25 s (position, speed, the hunter's rival and phase) and every skimmer contact the
gore reporter decided was logged, with instrumentation that was not committed. After second 30:

| | I2 seed 1 | I1 seed 1 | I4 seed 2 |
|---|---|---|---|
| gores in the match (all at 2-3 s) | 0 | 1 | 1 |
| petals taken | 0 | 0 | 0 |
| samples at 1400 u/s | 100% | 100% | 100% |
| time more than 700 u from the heap's centre | 91% | 91% | 91% |
| median distance from the centre | 3206 u | 3202 u | 3071 u |
| hunter has no rival inside its 1700 u hunt range | 71% | 71% | 71% |
| hunter running out / charging a rival / refuelling | 15 / 14 / 0% | 17 / 13 / 0% | 15 / 14 / 0% |
| passes of two rivals within 100 u / within 30 u | 0 / 0 | 2 / 0 | 0 / 0 |
| contacts the gore reporter decided | 7 (5 "not faster", 2 off the horn) | 0 | 0 |
| contacts scored | 0 | 0 | 0 |

- The hull reaches 1400 u/s 12.7 s after the start and never comes off it, turning included (lowest sample: 1400).
- Its loops reach 6000 to 10000 u from the centre; it dives through the heap about 5.8 times a minute, for about a
  second each time.
- Over the three matches the hunters started 258 charges (4.8 a seat a minute). 2 came within 100 u of the prey and
  none within 30 u (the horn reaches 20 u). The hunter was faster than its prey at any moment in 7 of the 258.
- The opening gores land at 2-3 s, while the four hulls leave the spawn side by side at 270-350 u/s. That is the
  "204 of 214 gores in the first 30 s" of the search below.
- A second lock sits behind the first: the gore asks the striker to be strictly faster than its victim
  (`VesselCombatHitByGore.asset` line 19, `requireFasterThanVictim: 1`; `VesselCombatHitBySkimmerEffectSO.cs` line 112,
  `>` at lines 161-162), and two hulls at the same top speed tie. One match with that rule switched off in memory only
  (I2 seed 1) still had 0 contacts and 0 gores after second 30, so the tie is not what stops the gores today: the
  hulls do not meet.

**Gores at Charge 0: the code is right, the text above is stale.** The gore has had no speed floor since the rework
(`RhinoGoreBySkimmerEffectSO.cs` lines 13-16, and `AdmitsContact` at lines 54-63 asks only that the rival is ahead of
the hull and within `hornReach`, 20 u, of the horn tip; `RhinoGoreSpeed` is retired). So a gore at I1 (Charge 0) is
the rule as built. "The loop" section of this file (the gore speed, 150 u/s at Charge 0, the Ramp Spool) and the
summary comment of `BullrushController.cs` (lines 8-10) still describe the old kit; neither was rewritten here, because
what the game's loop is now is its owner's to say.

**What would bring the gores back (a prototype, not committed).** With the AI allowed a throttle (the vessel reading
the replicated throttle channel for an AI as it does for a person) and the hunter setting it (0.2, about 280 u/s,
while turning, running out or without a rival; 1.0 once the nose is within 15 degrees of its run point on a charge),
shipped settings otherwise, the faster-than-victim rule on:

| Match | ended at | gores by seat | gores after second 30 | petals taken |
|---|---|---|---|---|
| I2 seed 1 | 107.7 s, at the gore target | 3, 1, 2, 0 | 5 | 3 |
| I4 seed 2 | 88.3 s, at the gore target | 2, 0, 3, 1 | 2 | 4 |

Both reached the target of 5; no match of the 236 in the search did. Two matches show the direction, not a rate: the
numbers 0.2 and 15 were first picks and were not searched, and Easy to Hard were not flown.

**Whose it is.** The throttle pin and the gore rule belong to the Rhino rework (`rw-rhino-ubcxqh`, Garrett,
2026-12-14). `who_works_where.py query` on these files, after `git fetch origin`, lists nothing landed in its window and
only `claude/ai-train-bullrush-1227` in flight. Three ways out, each its owner's decision:

1. The vessel lets an AI set the throttle; the hunter then governs speed (the AI owner's work, and the prototype
   above says it is enough). It changes a vessel file, so it needs the rework's owner.
2. The strict faster-than-victim rule: two hulls at the same top speed can never satisfy it.
3. An arena sized for a 1400 u/s hull, as "Why Jackstraw's heap" above already expects.

**Since then.** Yash chose to let the Rhino AI set its throttle; the fix and its confirm are in "The throttle
hunter" above. Nothing was flown in the Unity editor.

## AI (step 3), 2026-12-28: a day of search found no AI setting that beats shipped; nothing was written

Elemental loop step 3 for the Rhino's Charge (AI plan step `charge-arcade`), in Yash's session, on a 4-core 16 GB
cloud machine: a 35-minute baseline on 2026-12-27, then a search of about 17 hours (236 matches of 300 s). Mode
settings only: no vessel file is read or changed. **No AI number was changed**: the best candidate did not confirm on
fresh seeds, so `BullrushSettings.asset` and its generator are as they were.

**The finding that matters more than the search.** Of the 214 gores scored in 236 matches, 204 landed in the first
30 s of the match (the straight run from the spawn) and 10 in the 270 s after. Four Legendary hunters gore about once
in a 300 s match between them once the opening is over, whatever the AI settings; no match reached the gore target
(5), and a petal was taken in 9 matches of 236. The AI's knobs move the opening clash, not the game. What a
gore needs (a straight wind-up at full throttle to above the gore speed, and more speed than the victim) is not
something any of the searched settings gives a hunter in open play; that is a question for how the hunter flies
(`JackstrawHunter`, shared with the Thresher's game) or for the game's gore rule, and it is the next thing to look
at before another search.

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

**What a match costs here.** One headless player holds about 10 GB at the menu and more as a match runs, so one
match at a time. Boot to the menu is about 146 s of wall time; a 300 s match is about 280 s of wall time all told.
Three things had to be found first:

- With .NET's default heap limit the player threw `OutOfMemoryException` while loading `Menu_Main`, waited out the
  300 s menu deadline (668 s of wall time) and scored nothing (`scene-not-ready`). The judge now sets
  `DOTNET_GCHeapHardLimitPercent=5A` (90%), `DOTNET_GCConserveMemory=7` and `DOTNET_gcConcurrent=0` unless the caller
  set them; with those the menu is reached at 0.5 s sim.
- Two seeds in one process (to share the boot) ran out of memory on the second match, both times it was tried. The
  judge flies one seed a process unless `BULLRUSH_JUDGE_SEEDS_PER_PROCESS` says otherwise.

- A 300 s match ran out of memory on 16 GB (the player was killed at 12.8 GB). It needs swap (a 12 GB swap file was
  added in the session's container) and `DOTNET_GCHeapHardLimit=580000000` in the caller's environment. A machine
  with 32 GB should need neither.

**The shipped ladder, Legendary, 60 s matches, seed 1, one match a rung** (none reached the gore target in 60 s):

| Rung | gores by seat (Jade, Ruby, Jade, Ruby) | gores a seat a minute | petals taken a seat a minute |
|---|---|---|---|
| I1 | 1, 0, 0, 0 | 0.25 | 0 |
| I2 | 1, 0, 0, 1 | 0.50 | 0 |
| I3 | 1, 0, 0, 0 | 0.25 | 0 |
| I4 | 1, 0, 1, 0 | 0.50 | 0 |

Those 60 s rates (0.25 to 0.50 a seat a minute) were the opening clash only and do not hold over a match: at 300 s
the same ladder scores 0.03 (table below). Read no rate from a match shorter than the game.

**Run-out and charge time.** `BullrushSettings.asset` and its generator carry no `aiRunOutDistance`,
`aiRunOutSeconds` or `aiChargeSeconds`, so Bullrush flies the class defaults written for the Thresher (run-out 200 u
at Legendary, 6 s, 6 s). The search overrode them in memory: longer run-outs (500, 900) did no better than shipped,
no run-out and a 12 s charge were inside the swing.

**Gores at Charge 0.** A gore scored at I1 (Charge starts at 0) in 45 of the 59 I1 matches, though section
"The loop" says a gore at Charge 0 should not score. Settled in the diagnosis above: the code is right, "The loop"
is stale.

**The search (2026-12-27 to 28, on Yash's go-ahead relayed by his planning session).**
`Tools/Compute/evaluators/bullrush_campaign.py` ran it and can be restarted at any point: shipped on seeds 1-3 (its
seed-to-seed swing is the bar), 14 one-gene sweeps (a candidate not above shipped's mean after seed 1 was dropped),
a six-step walk from the best, then a confirm on seeds 101-103 with shipped as the control. **Verdict: not
confirmed.** The best of the search, `aiRetargetSeconds` 0.25, scored 0.09 against shipped's 0.03 on seeds 1-3 and
0.07 against 0.04 on the fresh seeds: +0.02, inside the 0.04 swing, and below shipped on I2 and I4. Every row is one
or two gores a match apart, so the order of the rows below is noise.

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

**To fly it again** (32 GB or more lets `REGATTA_JUDGE_WORKERS` rise by one a 10 GB):

    export DOTNET_ROOT=$HOME/.dotnet10 PATH=$HOME/.dotnet10:$PATH REGATTA_JUDGE_BIN=/tmp/judge-bin REGATTA_JUDGE_WORKERS=1
    export DOTNET_GCHeapHardLimit=580000000
    python3 Tools/Compute/evaluators/bullrush_campaign.py --state DIR/state.jsonl --phase all --doc

The sweeps are the `SWEEPS` list in the campaign file. A winner would be written through
`Tools/Build/author_bullrush_assets.py` (the `LADDERS` table, index 3) and its `--check`; none was.

**Not done (as of that search; the throttle hunter above replaced the shipped AI later the same day and flew the levels).** No winner, so the AI is the shipped one. Easy, Medium and Hard were not flown, so the order of the
levels is not known. 2v2 Rhino mirrors only; no human lobby, no 3-domain lobby. `bullrush_search.py`'s own command
line was never flown end to end (the campaign calls its functions). Why open play gives a hunter no gore was not
investigated: no flight was watched, only scores read. Not flown in the Unity editor
(`Docs/UNITY_VERIFICATION_CHECKLIST.md`). Rhino Charge step 3 stays where it was on the loop board.

## Platform rows it added

`GameModes.Bullrush`, `GameToastSituation.BullrushHint`, `EndConditionOverridesSO.bullrushGoreTarget` (+ Build twin,
getter, `TryGetAuthoredTurnTarget`, live/build rows, window rows), `MiniGameHUD` objective row,
`author_preview_spawns.SCENE_FOR_MODE`, the card on the Arcade grid, always unlocked, the build scene list, the toast
and preview libraries.

## Verification status

Authored headless, **not yet run in the editor**. Nothing in Unity has seen it: open it from the Arcade grid, check a
gore at cruise does not score at Charge 0 and does at Charge 10, and that the AI winds up before it rams.
