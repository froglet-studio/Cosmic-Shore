# Schooling lab: schooling swimmer behaviours for the HyperSea

The swimmer twin of `murmuration_lab` (flyers). A numpy 3D boids model whose 23-parameter genome is fitted so a
school reproduces a target collective signature, plus a GIF renderer. Lab proposals only: nothing here is in Unity
and no species is in `fauna_kit/lab_export.py`.

| file | what it is |
|---|---|
| `school_sim.py` | the model: `Genome` (23 params in `PARAMS`), `simulate`, `metrics` (polar, mill, nnd, extent, flatness, speed_cv, groups), `score`, `fit` (separable ES), `render_gif` |
| `school_lab.py` | the one CLI: `list`, `measure`, `refit`, `render`, `sheet`, `check` (the gate) |
| `species/<family>/<slug>.json` | one species: fitted genome, target, measured signature, score, render style, game note |
| `families/make_<family>.py` | how each family was first designed (seed genomes, targets, the parameters each fit was allowed to move) |

```bash
python3 Tools/Build/schooling_lab/school_lab.py check          # every stored score reproduces (~30 s)
python3 Tools/Build/schooling_lab/school_lab.py render all     # GIFs into out/ (git-ignored)
python3 Tools/Build/schooling_lab/school_lab.py refit <slug> --budget=200
```

Score is 0 for a perfect match to the target, more negative is worse. GIFs are not committed (they are in the
project's files); `render` remakes them in about 3 s each.

## The roster (21 species, 4 families)

- **driftglass**, luminous nebula swimmers: halo-mill, lantern-bloom, prism-ribbon, scatterglint, tidevault, twin-wraith
- **jelly** (pulsefloat), pulsing collectives: moonbell-bloom, salpline-chain, siphon-crown, combdrift-veil, pyroswarm
- **cosmic** (omnicrystal), crystal swimmers: omnicrystal-orbiter, prism-minnow, gyroid-eel, quasicrystal-dart, aurora-ribbon
- **predator** (evader), prey defined by how they react to a circling hunter (the player's ship could be it):
  shimmer-mackerel, krill-haze, flashburst-sardine, fountain-herring, vacuole-drift

`school_lab.py list` prints each one's current score.

## What does not work yet

- The hunter reactions that need more than a radial flee: flashburst-sardine (no visible burst), fountain-herring (no
  split-and-rejoin) and vacuole-drift (no hole round the hunter). Next: a proximity-triggered separation burst and a
  tangential steer-around force in `simulate`.
- gyroid-eel (two knots, no sheet), pyroswarm (a ball, not a migrating column), twin-wraith (one braided clump, not
  two schools) and aurora-ribbon (the refit found a hunter scatters it into streamers, so it now has one) read only
  partly as intended. Longer refits (`--budget=200`) or a sheet-holding parameter.
- Refits (2026-12-06, budget 48, 2 seeds, 260 steps) improved 17 of 21; best: tidevault -0.14, twin-wraith -0.20,
  salpline-chain -0.20, prism-minnow -0.21, quasicrystal-dart -0.21, krill-haze -0.27.
- No bodies: these are behaviours. A swimmer body is a `fauna_kit` spec (`/fauna-maker`), and the Unity port of a
  behaviour is a steering component reading these genomes; neither exists yet.

## Fixed since the first run (2026-12-05)

- `split` was a step at 0.5 (below it did nothing), so the fitter could not tune it; now smooth. `check` guards it.
- The camera centred on the mean of all agents and sized itself over the whole run, so fast or split schools rendered
  tiny; it now centres on the median each frame. With a hunter on, the camera is fixed on the arena and the hunter is
  drawn (red diamond).
- `fit` takes `seeds`.
