# Alpine cushion flora: 12 NCA flora species

Twelve alpine cushion plants, mosses and lichens, each trained as a 3D Growing Neural Cellular Automaton
(the flora prong of the NCA learned-ecology lab). Every species grows from one seed cell and holds its shape
when run to 3x its training length.

![targets](target_roster.png)

`grown_gallery.png`: for each species, the target is on top and what the network grew is underneath.

| species | train IoU | grown IoU (36 steps) | IoU at 3x horizon | drift | trained with damage |
|---|---|---|---|---|---|
| beard_lichen | 0.88 | 0.86 | 0.96 | 0.0001 | no |
| glacier_mouse | 0.62 | 0.64 | 0.85 | 0.0020 | yes (0.3) |
| haircap_moss | 0.36 | 0.29 | 0.30 | 0.0029 | no |
| llareta | 0.58 | 0.69 | 0.80 | 0.0025 | yes (0.3) |
| map_lichen | 0.69 | 0.56 | 0.73 | 0.0087 | no |
| moss_campion | 0.72 | 0.70 | 0.81 | 0.0014 | yes (0.3) |
| pixie_cup | 0.42 | 0.46 | 0.48 | 0.0037 | no |
| reindeer_lichen | 0.55 | 0.51 | 0.72 | 0.0007 | no |
| rock_jasmine | 0.70 | 0.59 | 0.73 | 0.0021 | no |
| rock_tripe | 0.49 | 0.49 | 0.51 | 0.0014 | no |
| saxifrage_cluster | 0.69 | 0.62 | 0.61 | 0.0007 | no |
| star_moss | 0.28 | 0.24 | 0.27 | 0.0063 | no |

## Files

| file | what |
|---|---|
| `alpine_species.py` | procedural RGBA voxel targets for the 12 species (`SPECIES`, `seed_pos`) |
| `nca3d_jax.py` | JAX port of the lab's `nca3d_trainer.py`: same perception (identity, Sobel x/y/z, Laplacian), 1x1x1 MLP with zero-init last layer, fire-rate mask, alive mask, sample pool with worst-sample reseed, per-tensor gradient normalisation, optional spherical damage |
| `species/<name>/` | `params.npz` (weights), `result.json` (metrics + loss/IoU history), `growth.gif` (growth then turntable), `target_vs_grown.png` |

Re-train one species: `pip install jax optax imageio scipy`, then
`python3 Tools/Compute/flora/alpine/nca3d_jax.py moss_campion /tmp/moss 400 16 0.3`
(args: species, out dir, iterations, grid size, damage probability).

## Limits

- **Small runs.** Trained on CPU only (no GPU, no torch) at 16^3 voxels, C=16 channels, hidden 48, 400 iterations,
  in about 15 minutes for all 12 at once. These are prototypes, not game-ready bodies.
- **Not the game runtime's architecture.** `NcaVoxelCore` (Docs/NCA_CREATURES.md) expects C=16 with hidden 128 and
  the lab's torch export; these weights are hidden 48 and cannot be loaded there. Retrain on a GPU at 24^3 to 32^3
  with the research `nca3d.py` to bring a species into the game.
- **Thin structures fail at 16^3.** haircap_moss and star_moss stalks are one voxel wide; beard_lichen scores high
  only because its strands vanish at this grid size and the twig alone is matched.
- **Colour drift.** Several grown species shift toward purple; 400 iterations is too few to learn colour well.
- **In Unity (2026-12-09) as growth-rule ports, not as these networks:** `Tools/Build/author_alpine_flora_assets.py`
  turns each shape into a `PhyllotacticFlora` species with four element configs; they grow in the Untested Lifeforms
  cell. Preview: `Tools/Build/alpine_flora_preview.py`.
