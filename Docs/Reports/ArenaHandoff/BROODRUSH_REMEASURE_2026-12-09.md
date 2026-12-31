# Brood Rush re-measure, 2026-12-09 (measure only, nothing re-tuned)

**Why.** Upstream changed Brood Rush hulls after Garrett's hand-off: the Stoat (Mass is the black hole's weight, Time 5
is Chain, one black hole per trigger, every speed 20% slower) and the Meerkat (Warren and Cave-in merged into Undermine).
This re-measures every card hull against the bar before anyone trusts the hand-off's numbers.

**Tree.** `claude/caleb-arena` 711f3337 (= bleeding-edge 82e00ab6 plus this project's notes) plus the three Amoebius
shims in PR #2659, without which the judge's player no longer builds on bleeding-edge.

**Setup.** `brood_judge.py`, Medium AI (the game default), 3 teams of 3, the card's 17 hulls dealt 9 to a match,
each hull once a match, Brood Rush intensity 2. 60 fps: deal seeds 11-19, 5 rounds each, **90 matches** (46-49 seats a
hull). 30 fps (`JUDGE_DT=0.0333`): deal seeds 11-16, **60 matches** (30-34 seats a hull). Every match scored. The
"runs" columns split the pool into 30-match runs (deal seeds 11-13, 14-16, 17-19), so each hull's spread is visible.
3 workers a box: 4 workers ran out of memory on a 16 GB container (peak 13.9 GB at 3).

**Bar.** Index 0.90-1.10 (a hull's VC + VD over its match's mean). **Garrett's numbers** are the judge on the
integration tree, 152 matches a rate (`BROODRUSH_REFIT_FPS.md` section 1, branch `claude/project-thread-nhk78v`).

| hull | 60 fps pooled | 60 fps runs | 30 fps pooled | 30 fps runs | Garrett 60 / 30 |
|---|---|---|---|---|---|
| Sparrow | 1.49 ± 0.11 **out** | 1.33 / 1.38 / 1.78 | 1.52 ± 0.09 **out** | 1.63 / 1.42 | 0.99 / 1.04 |
| TigerMoth | 1.23 ± 0.06 **out** | 1.16 / 1.26 / 1.27 | 1.26 ± 0.09 **out** | 1.24 / 1.27 | 1.27 / 1.49 |
| Dolphin | 1.05 ± 0.02 | 1.06 / 1.03 / 1.07 | 1.39 ± 0.04 **out** | 1.45 / 1.33 | 1.02 / 1.31 |
| Honeyguide | 1.05 ± 0.03 | 1.04 / 1.09 / 1.02 | 1.02 ± 0.03 | 0.97 / 1.07 | 0.99 / 1.03 |
| Shrike | 0.99 ± 0.04 | 1.02 / 0.95 / 0.99 | 1.00 ± 0.05 | 0.98 / 1.03 | 0.94 / 1.02 |
| Grizzly | 0.96 ± 0.02 | 0.96 / 1.02 / 0.89 | 1.03 ± 0.03 | 0.99 / 1.08 | 1.08 / 1.06 |
| Thresher | 1.09 ± 0.03 | 1.13 / 1.14 / 0.99 | 0.90 ± 0.03 | 0.89 / 0.91 | 1.00 / 0.81 |
| Manta | 1.00 ± 0.03 | 0.96 / 1.01 / 1.03 | 0.98 ± 0.03 | 0.98 / 0.98 | 1.01 / 1.02 |
| Meerkat | 0.96 ± 0.03 | 1.06 / 0.92 / 0.89 | 1.01 ± 0.04 | 1.11 / 0.89 | 1.02 / 1.04 |
| Rhino | 0.97 ± 0.03 | 0.93 / 1.00 / 0.99 | 0.92 ± 0.03 | 0.94 / 0.91 | 0.95 / 0.95 |
| Swordfish | 0.98 ± 0.04 | 1.10 / 0.94 / 0.90 | 0.91 ± 0.05 | 0.92 / 0.90 | 1.05 / 1.02 |
| Stoat | 0.93 ± 0.03 | 0.93 / 0.91 / 0.96 | 0.92 ± 0.04 | 0.85 / 0.97 | 0.98 / 0.98 |
| Squirrel | 0.96 ± 0.03 | 0.97 / 0.96 / 0.94 | 0.89 ± 0.03 **out** | 0.88 / 0.90 | 1.01 / 0.81 |
| Wrasse | 0.90 ± 0.05 **out** | 0.87 / 0.87 / 0.95 | 0.91 ± 0.06 | 0.92 / 0.90 | 1.02 / 0.97 |
| Orca | 0.83 ± 0.02 **out** | 0.88 / 0.80 / 0.82 | 0.86 ± 0.03 **out** | 0.85 / 0.88 | 1.02 / 0.96 |
| Scarab | 0.91 ± 0.02 | 0.89 / 0.93 / 0.91 | 0.69 ± 0.02 **out** | 0.69 / 0.69 | 0.97 / 0.76 |
| Urchin | 0.72 ± 0.07 **out** | 0.70 / 0.79 / 0.66 | 0.78 ± 0.10 **out** | 0.72 / 0.83 | 0.67 / 0.78 |
Wrasse at 60 fps is 0.897, just under the bar.

## Summary

- **Inside the bar:** 12 of 17 at 60 fps (Garrett: 15), 10 of 17 at 30 fps (Garrett: 11), 9 of 17 at both rates
  (Thresher, Honeyguide, Manta, Shrike, Swordfish, Rhino, Meerkat, Grizzly, Stoat).
- **New problem: the Sparrow.** About 1.5 at both rates, against Garrett's 0.99 / 1.04. That is outside every run
  (lowest run 1.33). Its lever is unchanged (0.4705), and no Sparrow prefab or ability change since 2026-11-24 obviously
  explains it. It now matches what Unity read in November (1.54 / 1.55), which Garrett put down to Unity's volume books
  not balancing for the Sparrow. **Traced (same day):** the 1.5 is real and Garrett's 0.99 was a judge artifact, a
  Sky Burst pool that broke after each process's first match on his tree (`BROODRUSH_SPARROW_TRACE_2026-12-09.md`).
- **The Orca fell** from 1.02 / 0.96 to 0.83 / 0.86. Expected: trunk has its lever at 0.8, not the integration tree's
  0.9784 (held lever, Garrett's open call 1).
- **The Stoat and the Meerkat (the reworked hulls) are inside the bar** at both rates: Stoat 0.93 / 0.92 (was
  0.98 / 0.98, now on the trunk lever 1.9373 rather than 2.2858), Meerkat 0.96 / 1.01 (was 1.02 / 1.04).
- **Unchanged, still out:** TigerMoth about 1.24 (at its 0.4 cap) and Urchin about 0.75 (at its 2.5 cap), Garrett's
  open call 3. The Dolphin still gains about 0.33 at 30 fps (1.05 to 1.39), AI frame-rate dependence as before. The
  Scarab still drops at 30 fps (0.91 to 0.69), as in the judge and Unity in November.
- **Lever differences from Garrett's tree** (trunk `brood_trail_levers.py` TABLE vs the integration tree): Orca 0.8 vs
  0.9784, Stoat 1.9373 vs 2.2858, Dolphin 1.871 vs 1.6466, Thresher 1.1475 vs 0.9141. These four are open call 1. Every
  other hull's lever is the same, so their moves come from upstream code.

Not run in the Unity editor. Not run at Legendary.

## Rerun

```
H=Meerkat,Wrasse,Urchin,Honeyguide,Stoat,Sparrow,Scarab,Squirrel,Dolphin,Orca,TigerMoth,Thresher,Shrike,Grizzly,Rhino,Swordfish,Manta
REGATTA_JUDGE_WORKERS=3 python3 Tools/Compute/evaluators/brood_judge.py --hulls $H --rounds 5 --deal-seed 11 \
  --difficulty Medium --n-teams 3 --team-size 3 --out c60_11.json      # JUDGE_DT=0.0333 for 30 fps; one chunk ~5 min
```
