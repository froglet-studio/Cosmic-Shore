# Thresher AI comparison: plan only (2026-12-01)

**Status: plan only. Nothing has been run.** The session that built `claude/thresher-games-c273fc` wrote it, and "I"
means that session. "The sync session" schedules work on Yash's PC. Yash's decision: the Thresher PR waits for this
comparison ("Yes, compare first"). **Still open:** whether Harvest only is enough. Branch status:
[`Docs/Reports/BLEEDING_EDGE_PR_QUEUE.md`](../Reports/BLEEDING_EDGE_PR_QUEUE.md).

Nothing here has been run, built, fetched, checked out or ported. I read files, git objects already on this PC, and
its free disk and memory. Yash chose to compare before the PR. This plan does not choose an AI or answer decision 9.

**Short answer**
- **Harvest: yes, on paper.** Both AIs can run on one build without changing either. An existing judge can run the
  matches, but cannot time plants or steals.
- **Haul: no, not without changing one AI.** They fly different arenas (bales and hoops). Changing the older one to
  fly hoops would make it a different AI.
- **No existing tool I found** counts plants while lapping a hoop, or steals during a plant. That part of the request
  is blocked.

## 1. Versions

- **Older AI:** claude/ms-ai-thresher, e9e0901033853df3cf96976840244c7bb76261fc. Its three commits change no C#.
- **Ours:** claude/thresher-games-c273fc at its head when the test starts. It is now
  3f3dbd307dff1f2aa4e2beef427cc84e50ade459, and the game code is from 42778a72c9. The wording commit will change the
  head. Record the full hash then, and check that no AI file changed.
- **Game version T, for both:** the merge of that head and the bleeding-edge tip that the PR will use. T does not
  exist yet. The local origin/bleeding-edge ref is cc9d65482810c6d98b6d166e64ed847028b0741a. I have not checked that
  against GitHub. The sync session makes T and records its hash. Do not use the older branch's tree as T: 930 commits
  behind that ref.
- **Another unmerged branch:** claude/fervent-pascal-o28ftt (ba86d443eb, 11 commits ahead of that ref). The hand-off
  names it as the lane holding decision 9. It changes ThresherExecutor.cs, which runs the ball and chain for both
  AIs. It shares no changed file with ours. If it merges before T is made, it is in T. If it merges after, the
  result does not cover it.
- "Older AI on T" means its settings on today's shared code. From e9e0901033 to our head, AIPilot.cs has 37 changed
  lines and ThresherExecutor.cs 26. So this does not reproduce its old test.

### Harvest: no port needed

HarvestReaper.cs is the same file (blob cebc25cddc) on the older branch, our head and the local bleeding-edge ref.
The AIs differ only in these values, which the judge's in-memory overrides can set without writing a file:

| Value | Older | Ours |
|---|---|---|
| HarvestSettings aiMowSeconds (Easy to Legendary) | 2, 3, 4, 5 | 3, 5, 7, 9 |
| HarvestSettings aiMowStandoff | 0, -10, -20, -25 | 0, -5, -10, -15 |
| HarvestSettings aiStrikeOvershoot / aiStrikeSeconds | 120 / 2.5 | 300 / 4.5 |
| Sling plantMinTurnDegrees / plantMinDistance | 10 / 0 | 70 / 120 |
| Sling slingIntervalSeconds / maxPlantSeconds | 0.2 / 1.5 | 1.5 / 3 |

- The other Harvest AI values and sling values match. disabledInModes also differs in the base policy, but only for
  Haul (93).
- The older sling values are in a separate file, ThresherAIBoostPolicy_Harvest. Neither our head nor the local
  bleeding-edge ref has it, so Harvest uses the base policy there. For an older-AI run, set those four values on the
  base policy in memory. From the code, that does the same thing in a Harvest-only process. **Check on T first:**
  no _Harvest or _Harvest_I<n> policy file exists, the base policy still matches, and the run notes list every
  override. Stop if any of these fails.
- Run each AI in its own process. Reset or record every value above for both, so nothing carries over.

### Haul: cannot be compared without changing an AI

- **Older:** steers round a bale at aiOrbitRadius 320 with the sling off. The bleeding-edge ref still has that
  arena and steering code (with 160), so it could run **there** with asset values only.
- **Ours:** HaulHauler laps each ring inside a hoop, counts prisms by hoop and ring, and holds the Winch. Bales have
  no rings, so running it there would need new AI behaviour, not a port.
- Running each AI in its own arena would compare AI plus field, not the AIs. That is not in this plan.

**A port of the older AI to hoops would change exactly this (nobody should do it yet):**
1. Bring its steering code back beside HaulHauler, with a way to choose one AI for the whole match.
2. _baleCentres becomes the hoop centres. _baleUnclaimed becomes the count of takeable prisms, summed over a hoop's
   rings. This also changes the rule: the old count was unclaimed prisms, and the new one is per team. NearestBale
   becomes the nearest hoop with a prism to take. Raiding keeps GetExplosionTarget, where ours raids hoops.
3. Put aiOrbitRadius (320) back in HaulSettingsSO, HaulSettings.asset and author_haul_assets.py.
4. Set disabledInModes to Haul (93) for that AI only, in memory.

The 320 u radius was searched on bales. Hoop rings are at 110 to 140 u, so the ported AI would be a new one that has
never been tuned for that field. A fair version would need tuning, and that is training. **I stop there. Yash
decides whether to port, accept a Harvest-only comparison, or do something else.**

### The Haul sling risk, from reading the code (not run)

HaulHauler gives AIPilot only a steering point, so the sling uses that point as its target. The base policy plants
when the target is at least 120 u away and at least 70 degrees off course.
- **Steady lap:** the point is about 75, 87 or 100 u away (rings 1 to 3), along the hull's path. Neither limit is met,
  so these rules alone should not start a plant. Being off the lap changes these numbers.
- **Start of a lap:** coming in along the axle about 45 u from it, the first point is about 125 to 134 u away and can
  be near 90 degrees off. **A plant can start here**, and it can last up to 3 s. A plant can also start on the way
  in. When the sling lets go it also releases the Winch, and the hauler checks for that every 0.5 s.

This narrows my earlier "may plant mid-lap" warning to the approach and the start of a lap. It does not clear it.
Only a run with the real sling can show how often it happens and what it costs.

## 2. Test

### Harvest

**Same for both AIs:**
- **Arena:** T's Harvest at each rung, with the card's own starting levels, crystals and fauna.
- **Target and length:** 600 prisms (T's value must still be 600), with a 300 s limit.
- **Seats:** 2 v 2, all Thresher, one AI setup per match. The judge parks the host outside the cell.
- **Difficulty:** Medium (what the launch panel opens on) and Legendary (used for the older results), kept apart.
- **Rungs:** I1 to I4, kept apart.
- **Seeds:** 301 to 310. The seeds documented for the older work are 1, 2, 11, 12, 21 and 22. Harvest's field is
  baked, so seeds are not ten new fields. They do not make a run repeat exactly either: the hand-offs report
  run-to-run noise.

| Runs | Sum | Matches |
|---|---|---:|
| Main | 2 AIs x 4 rungs x 2 difficulties x 10 seeds | 160 |
| Noise check: repeat I2 on the same seeds | 2 AIs x 2 difficulties x 10 seeds | 40 |
| **Total** | | **200** |

**Pilot first: 4 matches** (each AI, I1 and I4, Medium, seed 300, not counted in the results). It checks the build,
hulls, overrides, outputs, time and memory. Stop and report before the main run. The sync session decides whether
the remaining slot is worth it. Alternate the order of the AIs so changes in machine load do not favour one.
Keep every result, including failures. Report any failed, mismatched or timed-out match, and do not swap its seed.

| Measure | Can the judge record it? |
|---|---|
| **Main: time to 600** | Yes: race_s when the outcome is "ended". A timeout means "over 300 s", not 300 s. Report the share that finish |
| VC, VD, and VC+VD per second (matches differ in length) | Yes, per seat. Use team or match averages, because seats in one match are not independent |
| Stolen and hostile destroyed **volume** | Yes, per seat. These are not prism counts |
| Prisms stolen or destroyed, as **counts** | No. The game has a hostile prisms count, but the judge does not output it |
| Total presses per input | Yes. The older notes give plant totals, but I have not checked which press key means Plant. The pilot must confirm it, or plants go unreported |
| When each plant starts and ends | No |

The real sling is in this test: the judge flies each seat through AIPilot and its sling policy. Harvest has no hoops,
so it cannot answer the hoop question.

### Haul

**No Haul comparison is planned**, for the reason in section 1. If Yash approves a way round that, the test would
need I1 to I4, the 90 s clock (no prism target), the same hoops, seats, difficulty and seeds, and at least 10 matches
in each group plus noise repeats. It would also need these, for each seat:
- hoops touched and fully turned, prisms stolen and destroyed, VC, VD and volume held at the end
- **plants while lapping:** start, end, hoop, ring, and whether it was the approach, start of a lap or steady lap
- **what it steals then:** prism count and volume stolen from plant start to end. Compare rates per second with
  unplanted time in the same lap stage, and include time after release if the ball is still recovering

One AI has no "lap" state, so "lapping" needs one rule based only on position, used for both. For example: within
50 u of the hoop's plane and inside its outer ring, with a minimum time there. That rule must be agreed before
any results are seen.

## 3. Where it can run

- **Harvest matches:** Tools/Compute/evaluators/brood_judge.py with mode "Harvest". It runs the real game code in
  Amoebius, without graphics. BroodJudge.cs and RaceJudge.cs match between our head and the local bleeding-edge ref.
  This would be a local process, **not a Compute job**. My thresher_arcade_lab has no sling, so it is not used.
- The command line has no intensity option, but the script's existing judge() function does. Running all four rungs
  means calling that function directly, as massspace_ai_search.py does. That call is not a new judge, but nobody
  has written or tested it.
- **The judge cannot run one AI against the other.** It only accepts "shipped" for a seat's AI, and one policy file
  serves every Thresher in the process. Each match is an AI against itself.
- **Missing for the plant question** (please do not build any of this yet):
  1. plant start and end times for each seat
  2. each seat's position against the hoops, using the shared lapping rule
  3. each steal, with time, seat, prism, volume, hoop and ring
  4. something to join those three, plus prism counts in the results
- The game's replay recorder saves timed presses and hull positions 30 times a second. I found no tool that turns
  them into plants per lap. I have not confirmed that it records who stole each prism, or that it runs with this
  judge. It may be a source of data, but it is not an existing answer.
- **Plan step:** Harvest serves space-arcade. Any Haul work would serve mass-arcade. Both are in ai_plan.json.
  This is a check of two fixed AIs: no search, learning or tuning. **If it needs training or tuning, stop and say so.**
  While Compute is paused, CLAUDE.md allows checking an AI by hand "only as the AI plan allows". Please confirm
  that this check counts before giving it a slot.

**Not checked on Windows:** I have not run this judge here. A .NET 10 SDK folder (10.0.404) exists, but I have not
tried it. The default build folder is /tmp/regatta-judge-bin, so it needs REGATTA_JUDGE_BIN set to a folder outside
the repo. The build may also write intermediate files in the T checkout. T, including our new C#, has not been
compiled in Amoebius. The hand-off reports an earlier Amoebius build error (CS8121 in UIThemeLive.cs), and I have not
checked whether it still happens. If T does not build, stop and report it. Do not patch T.

## 4. Cost

| Item | Amount | Measured or guess |
|---|---|---|
| Build | about 50 s | Written in regatta_judge.py. Not measured here |
| Build memory | 2 to 4 GB | Guess |
| One game process | 2.5 to 3 GB | From the hand-off, on another machine. Not measured here |
| Processes at once | 1 (REGATTA_JUDGE_WORKERS=1) | Plan choice |
| This PC now | 31.9 GB RAM, 7.7 GB free; 9.6 GB commit free | Measured while planning. Check again before a slot |
| Time per match | 1 to 5 minutes | Guess. I found no recorded time |
| Pilot, 4 matches plus build | 10 to 30 minutes | Guess |
| All 200 matches | about 3.5 to 17 hours | Guess: 200 x 1 to 5 minutes. Replace it with the pilot's time |
| Build and results on disk | 1 to 3 GB, plus the T checkout (size not measured) | Guess |
| Unity | Not needed for the judge. T still needs its separate Unity compile and tests before the PR | From the code and the PR session's message |

Suggested limits: start with at least 8 GB of commit free, and stop a run if it falls below 4 GB. Both are guesses,
and the sync session sets the real ones. The full run does not fit a short slot. If it has to be shorter, agree on
which rungs, difficulties or seeds to drop before seeing results, and say that the result covers less.
Haul and plant timing have no cost here because no test for them exists.

## 5. How to read it

**Agree these rules before the pilot.** Report every rung and difficulty separately, with the number of matches,
median, spread, finish rate and every match's value. Do not pool them into one score.

**Evidence of a real Harvest difference, in one rung and difficulty:**
- The 95% bootstrap interval for the difference in **time to 600** excludes zero. Resample whole matches, not seats.
- The gap is at least 10%. That is a proposed limit for "big enough to matter", and Yash can change it.
- At I2, it is also bigger than the gap between each AI's two runs. I1, I3 and I4 have no repeats, so their results
  are less certain and need a repeat before anyone calls a gap real.
- If any match times out, do not compare averages. Compare finish rates and say that the time result is limited.
- With 8 groups, one result can look real by chance. A pattern across rungs is stronger than a single one.

If VC+VD per second points the other way, report both as a trade-off. Time to 600 stays the main measure, because it
is what Harvest scores.

**Not evidence of a real difference:** one seed or match, the best seat, a gap inside the repeat noise, a result on
VC+VD alone, or totals from matches of different lengths. An interval that includes zero means "no difference
shown", not "the AIs are equal". Ten matches a group may miss small differences.

**Do not compare with earlier results.** The older branch's +59-80% (Haul) and about 2x (Harvest) were changes in
VC+VD against the AI it started from. They used Legendary, two seeds and an older game. Harvest's target was 750
then. My lab uses a simple hull and no sling. None of these numbers can rank the two AIs.

**What it cannot show:**
- which AI wins head to head: in a match of an AI against itself, both teams' play affects the time
- **anything about Haul**, including whether our AI plants there or which Haul AI is better
- which change caused a Harvest gap: the steering values and the sling both differ, and this tests each AI as a whole
- how either AI plays against people, whether it is fun or fair, how hard it feels, or how it looks
- multiplayer, real networking, device performance, or how Unity behaves compared with Amoebius
- other hulls, team sizes, Easy or Hard, or later game versions

**The choice of AI is Yash's.** The result is evidence for it, and no score picks an AI or approves the PR.

## Decisions needed before any run

1. **Yash:** is a Harvest-only comparison enough for now? It leaves Haul and the plant question open. If not, should
   someone plan a Haul port, the missing recording, or both? Each would be new work needing its own go-ahead.
2. **Yash or the AI plan's owner:** does a fixed-AI check by hand count as allowed while Compute is paused?
3. **Sync session, after Yash finishes testing:** make and record T, set the memory limits, and give a pilot slot.
   The main run needs a separate slot after the pilot report.
