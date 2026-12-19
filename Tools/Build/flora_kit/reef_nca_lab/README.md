# Reef NCA lab: kelp, coral and reef flora grown by 3D neural cellular automata

Garrett, 2026-12-05 ("make new flora and fauna"). This lab adds **15 kelp, coral and reef species** to the NCA ecology
lab's flora prong. Each species is a procedural voxel target with its own palette. A small 3D Growing-NCA learns to
grow that species from **one holdfast cell on the seabed**, not from the centre of the grid as the earlier sphere and
gyroid targets did.

The lab does not change the game. It does not touch any C# file, asset, scene or prefab. What it ships is the species
shapes, the trainer, the trained preview models and the measurements. How a species would reach the game is in
"Path to the game" below.

| file | what it is |
|---|---|
| `reef_species.py` | the 15 species shapes (`make_species`), the holdfast seed, the trainer, the turntable renderer, and the CLI |
| `nca3d_core.py` | the NCA model, vendored from the lab's reference trainer `nca3d_trainer.py` so this folder runs alone |
| `bestiary.json` | each species' metrics, plus a digest of the target shape its model was trained on |
| `results/<species>/` | `model.pt` (weights + config), `growth.gif` (growth from the seed, then 2x the horizon), `target.png`, `grown.png`, `result.json` (metrics + loss/IoU history) |
| `contact_sheet.png` | every target beside what its model grows from a fresh seed |
| `targets.png` | every target, rendered at 24^3 |

## Commands

```bash
pip install torch numpy imageio pillow
python3 Tools/Build/flora_kit/reef_nca_lab/reef_species.py --check          # drift gate: the targets still match bestiary.json
python3 Tools/Build/flora_kit/reef_nca_lab/reef_species.py train sea_fan    # full run: 32^3, 3000 steps, 16 ch, hidden 96 (GPU)
python3 Tools/Build/flora_kit/reef_nca_lab/reef_species.py train sea_fan --fast --size 16 --iters 1200   # the CPU preview shipped here
python3 Tools/Build/flora_kit/reef_nca_lab/reef_species.py sheet            # rebuild contact_sheet.png + bestiary.json from results/
python3 Tools/Build/flora_kit/reef_nca_lab/reef_species.py targets          # re-render targets.png
```

If you change a species' shape, `--check` fails until you retrain that species and run `sheet`.

## How a species is built

- The volume is `(4, D, H, W)`, holding RGB and alpha. H is the vertical axis, and "up" is −y, so a side view shows the plant upright.
  The seabed is at y = 0.85.
- Shapes are built from capsules, balls and implicit surfaces (gyroid, spherical meanders). Every part is at least
  about one voxel thick (`r >= 1.7 / size`), so thin kelp blades and fan branches survive at small sizes.
- The seed is one live cell at the seabed centre (`seed_state`). The pool trainer reseeds the worst sample in every
  batch, so growth from that seed stays in training.
- **Every species has a holdfast at the seed cell, and `--check` gates it at 16, 24, 32 and 40.** A target that
  leaves the seed cell empty teaches the network to kill the seed at step 0. Ribbon kelp and lettuce coral did exactly
  that: they scored 0.00 for all 1200 steps. Seven more species were missing the cell at some size and grew only
  because a live cell sat next to it.
- Metrics:
  - `grown_iou`: the voxel IoU after growing from a fresh seed for the training horizon.
  - `stability_iou`: the IoU after another 2x the horizon.
  - `stability_drift`: the mean squared change over those extra steps.
  - `best_seed_iou` / `best_iter`: every 25 steps the trainer grows a fresh seed and keeps the checkpoint that grows
    best. That checkpoint is the shipped `model.pt`. Without this, brain coral reached 0.76 IoU mid-training and then
    collapsed to nothing by the last step (twice: 450 and 1200 steps).

## Species and results (CPU preview: 16^3, 12 channels, hidden 64, 1200 steps, batch 2)

| species | shape | voxels (16^3) | grown IoU | held IoU (2x horizon) | drift | best step |
|---|---|---|---|---|---|---|
| sea_fan | planar gorgonian branching net | 66 | 0.85 | 0.97 | 0.0005 | 1150 |
| pillar_coral | cluster of columns, rounded caps | 130 | 0.72 | 0.90 | 0.0008 | 1175 |
| brain_coral | dome with meandering grooves | 419 | 0.72 | 0.80 | 0.0019 | 750 |
| bubble_coral | vesicle cluster on a base | 228 | 0.70 | 0.81 | 0.0022 | 1175 |
| kelp_holdfast_forest | root haptera and 4 stipes | 180 | 0.58 | 0.59 | 0.0018 | 700 |
| barrel_sponge | three hollow tubes | 244 | 0.49 | 0.71 | 0.0039 | 1175 |
| anemone | column and 12-tentacle crown | 200 | 0.48 | 0.79 | 0.0050 | 825 |
| sea_whip | five wavy rods | 146 | 0.47 | 0.77 | 0.0036 | 950 |
| seagrass_meadow | 14 leaning blades | 263 | 0.46 | 0.52 | 0.0030 | 650 |
| ribbon_kelp | holdfast, three undulating sheets | 172 | 0.46 | 0.62 | 0.0024 | 575 |
| giant_kelp | stipe, alternating gas bladders and blades | 113 | 0.46 | 0.57 | 0.0014 | 875 |
| staghorn_coral | tri-radiate recursive branches, pale tips | 117 | 0.38 | 0.57 | 0.0033 | 1175 |
| table_coral | stalk and ridged cantilever plate | 160 | 0.37 | 0.60 | 0.0026 | 1175 |
| bull_kelp | thin stipe, bulb crown, 8 streamers | 106 | 0.32 | 0.43 | 0.0014 | 1100 |
| lettuce_coral | gyroid-ruffled dome on a base | 201 | 0.30 | 0.40 | 0.0041 | 1175 |

![contact sheet](contact_sheet.png)

## What the preview shows, and what it does not

- **These are previews, not finished species.** They were trained on a cloud CPU at 16^3, about 0.4 s per step. That
  resolution keeps the overall silhouette and the palette (stipe, bladders, crown, plate). It loses the fine detail:
  brain-coral grooves, separate sea-whip rods, and the bull kelp's streamers.
- Thin, branching species score lowest at 16^3 (sea whip, kelp, seagrass). Their success signal needs 32^3 to 40^3.
- No species was trained with damage, so regeneration is untested. The lab's A2 recipe (`damage_prob 0.5`) applies
  unchanged.
- Nothing here ran in Unity.

## Next runs (GPU)

Run `train <species>` with the defaults (32^3, 3000 steps, 16 channels, hidden 96), and use 40^3 / 4000 steps for
`sea_fan` and `sea_whip`. The success signals:

| species | success signal |
|---|---|
| bubble_coral, brain_coral | grown_iou > 0.75 (brain coral: grooves visible) |
| ribbon_kelp, table_coral, pillar_coral, barrel_sponge (interior stays empty), lettuce_coral | grown_iou > 0.6 |
| giant_kelp | grown_iou > 0.6, stability_iou within 0.05 of grown |
| staghorn_coral, anemone, kelp_holdfast_forest, bull_kelp | grown_iou > 0.5 |
| sea_fan | grown_iou > 0.45 and stays planar |
| sea_whip, seagrass_meadow | grown_iou > 0.4 |

The Notion backlog (NCA Ecology Lab, Experiment Backlog) should get one row per species, with
`Config: job reef_species | species <name> | size 32 | iters 3000`. Those rows were not created on 2026-12-05
because the Notion workspace had reached its plan's block limit. The on-PC runner also needs a `reef_species` job that
calls `reef_species.train(species, out_dir, iters, size)`.

## Path to the game

The game's NCA runtime (`NcaVoxelCore`, `Docs/NCA_CREATURES.md`) runs a different network than this lab trains. It
uses Sobel perception and a 64 → 128 → 16 MLP, and its fire draws match the research lab's JS runtime bit for bit.
To bring a reef species into the game:

1. Retrain it in that architecture on the research branch (`Tools/NCA/nca3d.py`), using this lab's target
   (`make_species`) and the holdfast seed.
2. Export it with `export_nca3d_creature.py`.
3. Give it a sessile flora glue in place of the swimming creature glue. That design choice is still open: whether a
   grown NCA plant is flora (a heart, grazed by herbivores) under `Docs/claude/ECOSYSTEM_DESIGN_PRINCIPLES.md` has to
   be decided first.
