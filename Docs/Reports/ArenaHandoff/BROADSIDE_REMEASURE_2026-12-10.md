# Broadside re-measure without the Thresher, 2026-12-10 (measure only, nothing re-tuned)

**Why.** Caleb asked for Broadside measured now without the Thresher, then again with it once Garrett's omni crystal
change lands (the Thresher's bigger hit radius was rejected, see CALEB_ARENA_LOG.md 2026-12-10).

**Tree.** `claude/caleb-arena` bfdbbd6e (bleeding-edge 82e00ab6 + this project's notes + the Amoebius shims of #2659).

**Setup.** `broadside_judge.py` (Amoebius, each hull's shipped AI), 4v4, timed 240 s, every hull at rest (level 0),
intensity 2. Hulls: the card's six (Scarab, Stoat, Brittle Star, Meerkat, Angler, Jacks) plus Orca and Grizzly, which
Garrett judged in band but are not on the card. Thresher left out. With 8 hulls every match seats all 8; the teams are
reshuffled each match. 3 runs of 15 matches (plan seeds 1, 2, 3), 45 matches pooled. Run in chunks of 3-6 matches
(`/tmp/brs/bs_chunk.py` style: `plan(H, 15, seed)` sliced into `judge(matches=...)`), 3 workers (peak 11.5 GB).

**Bar.** Share 0.90-1.10 (points over the match's mean per seat). **Garrett's numbers** are from 2026-11-23: 21 runs
pooled over rest and L5 starts, in a field that also had the Swordfish, so they are a guide, not a like-for-like.

| hull | on card | pooled share (45 matches) | run 1 / 2 / 3 | Garrett 11-23 |
|---|---|---|---|---|
| Brittle Star | yes | 1.22 ± 0.09 **out** | 1.35 / 0.98 / 1.34 | 1.16 |
| Jacks | yes | 1.17 ± 0.09 **out** | 1.18 / 1.18 / 1.17 | 0.95 |
| Stoat | yes | 1.04 ± 0.10 | 0.91 / 1.18 / 1.02 | 1.01 |
| Orca | no | 1.03 ± 0.09 | 1.26 / 0.94 / 0.88 | 1.33 |
| Angler | yes | 1.03 ± 0.08 | 0.86 / 1.09 / 1.13 | 0.98 |
| Meerkat | yes | 0.97 ± 0.08 | 0.95 / 1.06 / 0.90 | 0.93 |
| Scarab | yes | 0.83 ± 0.06 **out** | 0.97 / 0.90 / 0.61 | 1.02 |
| Grizzly | no | 0.72 ± 0.07 **out** | 0.53 / 0.67 / 0.95 | 0.87 |

## Summary

- 4 of 8 inside the bar; of the six card hulls, 3 inside (Stoat, Angler, Meerkat).
- Too strong: Brittle Star (as in November) and now Jacks (steady 1.17 in all three runs; was 0.95).
- Too weak: Scarab (was 1.02; one bad run of 0.61 drags it) and Grizzly (was 0.87; the grizzly-v3 kit landed after
  Garrett's run).
- The Orca's November problem (1.33) is gone at 1.03, with no lever written. Its missile and bomb visuals were
  reworked on 2026-12-09 (#2687 changed missile bursts); not traced further.
- Runs swing a hull by up to 0.35, so these are a baseline, not a verdict. Not run at L5, not run in Unity.
- No CI or gate check depends on these numbers: bleeding-edge and this branch were green before the run.

Next: the same run with the Thresher added once Garrett's omni crystal change lands.
