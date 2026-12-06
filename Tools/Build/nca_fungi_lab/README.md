# NCA fungi lab: bioluminescent deep-forest fungi

Fourteen glowing fungi grown by a **3D Growing Neural Cellular Automaton** (Mordvintsev lineage). Each species is one
small network (3,516 parameters) that grows its whole body from a single spore cell, holds the shape when run past its
training horizon, and regrows a sphere cut out of it. Made in the NCA ecology lab project (Garrett, 2026-12-05); the
trainer is adapted from the lab's `nca3d_trainer.py`.

**This is a lab, not game content.** Nothing here is wired into Unity. The in-game NCA path is
`Docs/NCA_CREATURES.md` (the lizard's `NcaVoxelCore`); a fungus would need its own port through that path, with a
different network shape (this one is 12 channels, 5-kernel perception, 60 → 48 → 12).

| file | what it is |
|---|---|
| `fungi_targets.py` | the 14 procedural target volumes: RGBA, z up, a dim body colour and a bright glow colour |
| `fungi_nca.py` | trainer + glow renderer; writes `growth.gif` (growth then turntable), `regen.gif`, `final.png`, `target.png`, `model.pt`, `result.json` per species |
| `species/<name>/` | the first-pass result of each species (GIFs left out to keep the repo small; re-run to get them) |
| `metrics.json`, `contact_sheet.png`, `target_gallery.png` | every species' numbers; target beside grown; the 14 targets |

## Run

```bash
pip install torch numpy imageio pillow
python3 Tools/Build/nca_fungi_lab/fungi_nca.py <species> [iters=800] [out_dir=runs] [size=20] [hidden=48]
# all 14, four at a time:
python3 -c "import sys;sys.path.insert(0,'Tools/Build/nca_fungi_lab');from fungi_targets import SPECIES;print(*SPECIES)" \
  | tr ' ' '\n' | xargs -P4 -I{} python3 Tools/Build/nca_fungi_lab/fungi_nca.py {} 2000 runs 32 96
```

It uses CUDA when it is there. The spore is planted on the target's lowest voxel nearest the vertical axis
(`pick_seed`): a fixed bottom-centre seed never grew `fairy_ring` or `shelf_bracket` at all, because neither shape
touches that voxel and the lone seed cell dies.

## First-pass results (CPU only, under-trained)

Trained in a cloud session with no GPU: 300 iterations at 20³, batch 2, 36-48 steps, damage training from iteration
120, about 6 minutes per species on one CPU thread. The bodies read as soft glowing wisps rather than crisp forms.
IoU is voxel IoU of alpha > 0.1 against the target: best during training, after 3× the training horizon
(stability), and after a radius 0.2-0.4 cut and 48 steps of regrowth (regen). Drift is the mean squared state change
between the grown body and 96 steps later.

| species | form | best IoU | stability IoU | regen IoU | drift |
|---|---|---|---|---|---|
| `trumpet` | hollow funnel (chanterelle/trumpet) with gold glowing ridges | 0.343 | 0.491 | 0.511 | 0.00761 |
| `morel_honeycomb` | morel: pitted honeycomb head, orange glowing ridges | 0.501 | 0.483 | 0.466 | 0.003147 |
| `lantern_cap` | single stem, broad dome cap, cyan gills glowing underneath | 0.325 | 0.441 | 0.364 | 0.007331 |
| `veil_lantern` | stinkhorn with a teal lattice skirt (the veil glows) | 0.329 | 0.367 | 0.375 | 0.001394 |
| `shelf_bracket` | three bracket shelves on a trunk, amber glowing rims | 0.347 | 0.362 | 0.382 | 0.002181 |
| `puffball_orbs` | five puffballs on the ground, speckled gold glow | 0.472 | 0.361 | 0.418 | 0.004765 |
| `jelly_ear` | wavy jelly-ear sheet on a short base, pink glowing rim | 0.304 | 0.336 | 0.343 | 0.002686 |
| `coral_spire` | branching coral fungus with violet glowing tips | 0.298 | 0.312 | 0.338 | 0.002817 |
| `pagoda_tiers` | four stacked caps on one stem, blue glowing undersides | 0.275 | 0.284 | 0.252 | 0.002164 |
| `fairy_ring` | seven small mushrooms on a glowing ring of mycelium | 0.248 | 0.264 | 0.291 | 0.002382 |
| `mycelium_web` | ground web of filaments with glowing nodes and one fruiting body | 0.264 | 0.261 | 0.248 | 0.000715 |
| `ghost_cluster` | four leaning stems with small lime caps, a Mycena-style tuft | 0.23 | 0.26 | 0.273 | 0.000673 |
| `lattice_cage` | cage fungus: a holed magenta shell around a glowing core | 0.253 | 0.208 | 0.212 | 0.007276 |
| `anemone_stalk` | tall stalk crowned by eight curling magenta tendrils | 0.325 | 0.206 | 0.254 | 0.001445 |

Thin and hollow shapes (cage, anemone tendrils, the veil's net) are the weakest at 20³: they need a finer grid.

## Next

- Retrain on a GPU at 32³, hidden 96-128, 2,000+ iterations (command above). Not yet measured
  at that scale.
- Bring the best ones into the game through the `Docs/NCA_CREATURES.md` path (a sessile flora variant of
  `NcaCreatureFauna`), after a `/flora` + `/ecology` pass on what a glowing fungus is as a species.
