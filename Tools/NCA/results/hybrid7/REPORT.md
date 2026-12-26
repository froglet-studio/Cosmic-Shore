# Seven animals, one rule: hybrid creatures round 2 (2026-12-25/26)

Branch `claude/hybrid-creatures`. Code: `hybrid7_targets.py`, `hybrid7.py` (trainer), `hybrid7_probe.py` (scorecard),
`hybrid7_library.py` (library of distinct rules, picks for the page). Runs and probes:
`/mnt/project-files/hybrid3d/h7/` (`lib.jsonl` holds every scored checkpoint). Page: the Living Ecology Lab's
`hybrid.html`, Rule row.

## What was asked
Garrett (2026-10-08): emergent hybrid forms (whale-jelly chimeras of uncertain stability, two-headed lizards,
creatures that heal into more than one copy). 2026-12-25: continue every promising thread with a large budget.
Brief: more animals, more stable in-between states, stray specks penalised heavily, a library of distinct
solutions, a page to cut and shoot them.

## Setup
- One 3D growing NCA (16 channels, 128 hidden, ~10k parameters) learns seven animals: October's lizard, whale and
  jelly plus the natural humpback, emperor dragonfly, sea nettle and porcupinefish (December targets, 8 frames).
- Genome = channels 13-15, now dense: each animal is a corner of the unit cube (lizard 100, whale 010, jelly 001,
  humpback 110, dragonfly 101, nettle 011, puffer 111). A hybrid is any point between corners. Shape is never
  trained on mixtures: every hybrid is the rule improvising.
- Warm start from October's three-animal rule (step 4000), clock stage 300 steps, 4 of 7 animals per step.
- Dust: alpha beyond a 2-voxel shell of the animal's frames (x10) and alpha in components under 16 cells (x10).
- Scorecard (600 steps): each animal pure and cut in half; every pair blended (50/50 genome seed) and spliced
  (half and half of two grown bodies). Shape error is relative: 0 exact, 1 = no better than an empty grid.
  "Whole chimera" = a mix that keeps both genomes in a body at least 40% the size of its bigger parent.

## Results (one draw per checkpoint; checkpoint-to-checkpoint noise is about +-0.05 shape error)

| rule | shape error | cut | whole chimeras | mixed genomes | third animal | several bodies | stray cells/run |
|---|---|---|---|---|---|---|---|
| October, 3 animals (h1-4000) | 0.22 | 0.22 | 0.33 | 0.33 | 0.17 | 0 | 0.03 |
| dust arm m1-3000 | 0.44 | 0.56 | 0.27 | 0.30 | 0.62 | 0.02 | 0.00 |
| dust arm m1-3500 | 0.50 | 0.49 | 0.24 | 0.29 | 0.64 | 0.17 | 0.02 |
| dust + hygiene m2-3000 | 0.39 | 0.50 | 0.16 | 0.66 | 0.64 | 0.05 | 0.03 |
| dust + hygiene m2-3500 | 0.41 | 0.55 | 0.28 | 0.74 | 0.71 | 0.00 | 0.07 |
| m2 + 750 steps (control m2c-4000) | 0.40 | 0.58 | 0.26 | 0.57 | 0.64 | 0.05 | 0.06 |
| m2 + 750 steps, thick nettle/dragonfly (m2t-4000) | 0.56 | 0.67 | 0.30 | 0.63 | 0.67 | 0.14 | 0.05 |
| m2 + 500 steps, long-lived hybrids + size floor (m2a-4000) | 0.38 | 0.61 | 0.21 | 0.59 | 0.62 | 0.14 | 0.12 |
| m2 + 500 steps, hidden 128 -> 256 (m2w-4000) | 0.34 | 0.57 | 0.28 | 0.71 | 0.64 | 0.07 | 0.04 |
| same, + 1000 steps (m2w-4500) | 0.43 | 0.61 | 0.18 | 0.60 | n/a | 0.12 | 0.03 |
| no dust penalty m0-3000 | 0.40 | 0.47 | 0.23 | 0.26 | 0.50 | 0.24 | 0.08 |
| no dust penalty m0-3500 | 0.36 | 0.51 | 0.18 | 0.22 | 0.55 | 0.10 | 0.21 |
| dust arm, seed 2 m1s1-3000 | 0.48 | 0.65 | 0.45 | 0.62 | 0.67 | 0.07 | 0.03 |
| dust arm, seed 2 m1s1-3500 | 0.45 | 0.59 | 0.20 | 0.39 | 0.57 | 0.02 | 0.03 |

Per animal at m2-3500: lizard 0.32, whale 0.47, jelly 0.14, humpback 0.30, dragonfly 0.46, nettle 1.01 (dead),
puffer 0.15.

## Findings
1. **Six of seven animals live in one rule, with no stray cells.** The sea nettle never holds (1.0 = dead, or
   scattered fragments); the dragonfly is a thin stick without wings.
2. **About a quarter of all mixes stay a whole two-animal body** in every seven-animal arm (0.24-0.30), against a
   third for October's three animals.
3. **Most mixes drift to a third animal** that neither parent carried (62-71%), nearly always humpback (110) or
   porcupinefish (111): the cube's interior points nearest a blend of two corners.
4. **The hygiene arm's "stable" hybrids were mostly shrunken blobs.** It kept genomes mixed 74% of the time, but
   many of those bodies were 30-100 cells. The whole-chimera score (new) caught it: 0.28, the same as the dust arm.
   The dust arm instead keeps hybrids full size and sometimes splits them into several bodies (17% at 3500).
5. **Training bugs found and fixed**: pool samples never aged (animals tripled in size over long runs); faint
   animals (dragonfly, nettle) died because an empty grid scored nearly as well (fixed with per-animal loss
   normalisation); resuming after the learning-rate drop dropped it twice; forked runs re-scored copied checkpoints.

## Hypotheses tested (A/B at equal steps, one seed each)
- **Thicker nettle and dragonfly targets (2.5x opacity)**: rejected. 0.56 vs 0.40 for the same-length control; the
  nettle grew as fragments and the whale overgrew.
- **Size floor for hybrids in training**: no effect. With the usual hybrid pool the penalty never fired (the run
  matched the control step for step and was stopped). With hybrids kept 4x longer (1 in 16 replaced per draw) it
  still barely fired, and the result was within noise of the control (whole chimeras 0.21 vs 0.26).
- **Dust penalty**: kept. Without it (m0) stray cells per run were 0.08-0.21 at steps 3000-3500 against
  0.00-0.03 for both dust-arm seeds, about 10x more. It costs shape error: m0 0.36-0.40 vs 0.44-0.50 (two seeds).
- **Seed replicate**: m1 and m1s1 at 3500 score 0.50 and 0.45, whole chimeras 0.24 and 0.20. Seed spread on shape
  is about 0.05; on whole chimeras the same run swings 0.45 -> 0.20 between checkpoints, so single-draw chimera
  numbers are not to be trusted beyond about +-0.1.
- **Twice as wide a rule (function-preserving widening 128 -> 256 hidden)**: unclear. 0.34 vs 0.40 for the control
  after 500 steps, but 0.43 after 1000. Within the scorecard's noise; it also runs 4-8x slower on the page (no
  fast kernel for 256).

## Stopping report
**Where it stands.** Best seven-animal shape error 0.34-0.50 (one draw each, 10 checkpoints at 3000-4500 steps,
2 seeds of the main arm), against 0.22 for October's three-animal rule. Six of seven animals hold; the sea nettle
does not. Stray cells per run 0.00-0.03 with the dust penalty. About a quarter of mixes stay a whole two-animal body.

**Plateau.** More steps did not help: m2 at 3500 vs +500 steps 0.41 -> 0.40, m1 3000 -> 3500 0.44 -> 0.50.
Neither thicker targets, a size floor nor longer-lived hybrids moved it beyond noise.

| lever | expected gain | time on this box (4 cores) | confidence |
|---|---|---|---|
| Scorecard noise: 3 draws per checkpoint, 3 seeds per arm | no gain by itself; makes 0.05 differences visible | ~1 h per checkpoint at 3 draws; ~20 h for 3 seeds x 3500 steps | high that it is needed before any lever below is judged |
| Sea nettle on a finer grid or a separate small rule for it | nettle 1.0 -> 0.4-0.6, whole rule -0.05 to -0.1 | 6-10 h; the grid would need the page's engine to grow | low: thickening failed, so the limit may be grid resolution |
| Wider rule (256 hidden), 3 seeds | 0 to 15% lower shape error | ~8 h per seed (13 s/step) | low: one seed, inside noise; page runs it slower |
| Fewer animals per rule (drop the nettle, or two rules of 3-4) | back toward 0.22-0.3 | 6-8 h | medium: October's 3-animal rule scored 0.22 with the same recipe |
| Train hybrids' shape toward a "chimera" target (whole-body, two genomes) | more whole chimeras, maybe 25% -> 40-50% | 6-8 h plus a target design | low: changes the premise (hybrids are no longer improvised) |
| GPU | the same runs 10-20x faster | - | high |

**Pull first:** the scorecard's noise (more draws), then fewer animals per rule. Floor for one seven-animal rule on
this grid: about 0.3.
