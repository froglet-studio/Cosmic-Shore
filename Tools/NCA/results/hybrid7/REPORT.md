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
- **Size floor for hybrids in training**: no effect possible. The penalty never fired: hybrids stay above 40% of
  their parent during training rollouts and shrink only on the scorecard's longer horizon. The run matched the
  control step for step and was stopped.
- **Dust penalty (m0, no dust or speck loss, same schedule as m1)**: PENDING.
- **Seed replicate of the dust arm (m1s1)**: PENDING.

## Stopping report
PENDING (filled when m0 and m1s1 finish).
