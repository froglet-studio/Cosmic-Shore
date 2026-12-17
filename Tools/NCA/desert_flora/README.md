# Desert succulent flora: 3D Growing NCA drafts

Fourteen desert succulent species, each a procedural voxel target grown by its own 3D neural cellular automaton from
a single seed cell at soil level (Garrett, NCA ecology lab, 2026-12-05). This is research tooling: nothing here is
read by the game yet.

| file | what |
|---|---|
| `species.py` | the 14 targets as RGBA volumes `(4, S, S, S)`, axis order (z, y, x), y up: saguaro, barrel, agave, prickly_pear, organ_pipe, lithops, echeveria, ocotillo, candelabra, mammillaria, aloe, boojum, hedgehog, star |
| `train_desert.py` | the trainer, adapted from the lab's `nca3d_trainer.py` (Drive `nca_ecology_lab`): same NCA3D (identity, Sobel x/y/z, Laplacian perception, zero-init update, fire rate 0.5, alive mask), plus the soil-level seed, pool training with optional sphere damage, front/side/top renders, and grown / 3x-horizon / regrow metrics |
| `rerender.py` | re-renders growth GIFs, stills and `gallery.png` from saved checkpoints |
| `results/` | per-species `*_result.json` (metrics and loss history), `*_model.pt` (6,224-parameter checkpoints) and `gallery.png` (each tile: NCA at 30 steps above, target below; front, side, top) |

Run: `python3 train_desert.py <species> [iters] [damage_prob] [out_dir]`, then `python3 rerender.py <out_dir> <dest>`.
Needs `torch`, `numpy`, `imageio`.

## Results (CPU drafts)

Trained on a 4-core cloud CPU with no GPU: grid 20³, 16 channels, 64 hidden, batch 3, 22-30 growth steps,
230 iterations each, four in parallel (about 1.15 s per iteration per core). Damage probability 0.3 on six species.
Grown IoU is measured at 30 steps, stable IoU at 90 steps (3x horizon), and regrow IoU 30 steps after a sphere is cut
out of the grown plant. These numbers come from `results/*_result.json`, written by `train_desert.py`.

| species | grown IoU | stable 3x | regrow | drift | damage |
|---|---|---|---|---|---|
| barrel | 0.734 | 0.187 | 0.239 | 0.03994 | 0.0 |
| lithops | 0.61 | 0.289 | 0.285 | 0.01119 | 0.3 |
| star | 0.565 | 0.444 | 0.499 | 0.00307 | 0.3 |
| boojum | 0.548 | 0.567 | 0.515 | 0.00157 | 0.3 |
| mammillaria | 0.536 | 0.279 | 0.351 | 0.00673 | 0.0 |
| echeveria | 0.437 | 0.562 | 0.532 | 0.00202 | 0.0 |
| aloe | 0.419 | 0.494 | 0.444 | 0.00032 | 0.0 |
| prickly_pear | 0.339 | 0.392 | 0.356 | 0.00041 | 0.3 |
| organ_pipe | 0.325 | 0.355 | 0.305 | 0.00296 | 0.0 |
| hedgehog | 0.323 | 0.215 | 0.237 | 0.00615 | 0.0 |
| saguaro | 0.312 | 0.535 | 0.419 | 0.00234 | 0.3 |
| agave | 0.305 | 0.248 | 0.256 | 0.00279 | 0.0 |
| candelabra | 0.29 | 0.304 | 0.303 | 0.0031 | 0.3 |
| ocotillo | 0.264 | 0.299 | 0.298 | 0.00141 | 0.0 |

The networks learned each plant's silhouette and colour bands. They did not learn fine detail (saguaro arms, spines,
flowers). Thin, spiky shapes (ocotillo, candelabra, agave) are the weakest. Barrel reaches the best match but drifts
after growth.

## What it would take to reach the game

- **Train properly on a GPU**: 32³ grid, hidden 128, about 3,000 iterations per species.
- **Match the game's runtime.** `NcaVoxelCore` (`Docs/NCA_CREATURES.md`) runs C=16, a 64 → 128 → 16 MLP over identity
  plus Sobel perception (4 kernels × 16 channels), with mulberry32 fire draws. This trainer adds a Laplacian kernel
  (80 inputs) and uses hidden 64, so these checkpoints do not load there. Retrain with the game's architecture and
  export through the lab's `export_nca3d_creature.py` shape.
- **A flora glue.** `NcaCreatureFauna` is a creature. A plant needs its own glue under the flora growth law
  (`/flora`, `Docs/ECOSYSTEM.md`): rooted at its heart, no swimming, and element expression.
