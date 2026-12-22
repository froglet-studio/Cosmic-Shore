---
name: cell-maker
description: Make a NEW Cosmic Shore cell - a distinct world with its own form, plants and creatures - from an idea to a playable entry in the Toy Box Cell Selector, seen in pictures before Unity. Use on "/cell-maker", "make a new cell", "make a <thing> cell", "build <name> from the lineup", "more cells", "add a biome / world / environment", or to change how a cell-kit cell looks, is planted or is stocked. One Python file per cell, no new C#. For the ecology rules use /ecology, for a missing plant /flora, for a missing creature /fauna-maker.
---

# Cell maker

A cell is a world a pilot recognises in one glance and wants to fly through in the next. Garrett's order: quality first,
then breadth. Two cells were made to this bar and are the examples to open first: `medusae.py` and `combwild.py` in
`Tools/Build/cell_kit/cells/`. Load `/ecology` before you start; its laws hold here and are not repeated.

## 1. Pick the idea

`Tools/Build/cell_kit/lineup.py` holds concepts that are drawn but not built, each with what a pilot does there, the
plants and creatures the game has for it, and what it lacks. Take one, or add one. An idea is ready when you can say:

- **One subject.** A living thing or something it makes, at a size nobody has met it. "Six jellyfish in procession", not
  "an ocean theme".
- **One line to fly.** What the subject gives a vessel: a loop, a lane, a tube, a window, a rail to skim.
- **A silhouette no other cell has.** Compare with the shipped worlds: Yggdra (tree), Daedala (maze), Orrery (rings),
  Zephyr (wind), Caldera (forge), Geode (crystals), Ourobor (serpent), Garland (knotted boughs), Hesperides (terraces).
- **No up.** Seat the subject on a figure with no top: the octahedron's or cube's corners, a tetrahedron,
  `world.fibonacci(n)`. A subject whose nature is one body (a nautilus, a kraken) may have an axis.

Nearly every cell shares one membrane, core and backdrop, so form, colour blocks and cast must carry the difference.

## 2. Write the world: `cells/<key>.py`

It states `KEY` (the file's name), `NAME`, `DESCRIPTION` (one or two sentences a player reads: what to do there; no
colon), `SEED`, `build(w)`, `SHOTS`, `FLORA`, `FAUNA`, `HIVES`. Copy `medusae.py`. The builder is `world.World`:
`rod` (a line of prisms), `ring`, `plate`, `add`, `sow`; `lineup.surface` lays panes over any f(u, v).

- **Room**: prisms stand from 416 to 1176 units out. `add` drops what falls outside and counts it in `w.outside`; a
  subject that loses more than a few prisms is badly placed.
- **Size**: 5,000 to 12,000 prisms. Spend them on length and silhouette. A vessel needs gaps of 100 units or more.
- **Colour**: whole subjects or large parts in one team's colour, the neutral blue as the accent that explains the form
  (a stripe, a rim, a heart). Give each team the same parts so volumes match; the kit then thins the heavier team to
  equal. A thinning factor under 0.8 means the layout itself is unfair.
- **Gaps**: `fill` 0.80 to 0.90 along a line. Lay the important parts first, because in a clash the later prism yields.
- **Danger** only where the subject would really hurt (a sting, a spine) and where a pilot can see it coming.
- **Shielded** prisms are drawn as an octahedron three times the box: small ones make drops and jewels, big ones clash.
- **Randomness** only from `w.rng`. Prefer none.
- **Planting ground**: `w.sow(at, up, kind)` where a plant belongs, up being the way it grows: `BED` on a face, `WATER`
  hanging, `BASKET` inside, `CLIMB` for a centrepiece, `LEDGE` on a rim. Leave the plant's height free above each site.

## 3. Cast it

Read the choices: `ls Assets/_SO_Assets/Lifeforms`, one line each in `Tools/Build/author_spawn_matrix_roster.py`.

- **Plants**: 7 or 8 species, each with a job (a carpet, a hanging fringe, a centrepiece, tall marks on the rim), in
  mixed elements. Mass plants are armoured and Charge plants are all danger, so Time and Space must feed the grazers.
- **`scale` matters more than count.** Shipped plants are 15 to 100 units tall beside a world 2,400 across: at their own
  size most vanish. `lifeforms.plant(species, element)` gives the true size; aim for 60 to 150 units where a pilot passes.
  Only phyllotactic plants take a scale (`write` refuses others).
- **Creatures**: 6 to 8 species that belong to the subject. Their configs are referenced, never copied, so they start
  at 4 and stop at 8. Mix sizes and ways of moving. Bees come from a hive, a plant: list it in `HIVES`.
- **A gap** you find goes in the lineup row's last field and, when it is wanted now, to `/flora` or `/fauna-maker`. Ship the
  cell without it; add it when it has a config for each of its four elements.

## 4. Look, and look again

```bash
python3 Tools/Build/cell_kit/cell.py look <key>             # every shot, plants and creatures in place, and a sheet
python3 Tools/Build/cell_kit/cell.py look <key> near,whole  # only some shots, for a quick turn
```

Open the sheet yourself. Take at least one shot of the whole cell, one along the flying line, and one from 100 units.
Do not run two at once: they share a build folder. Pass only when all of these are true:

1. A stranger could name the subject from the whole shot.
2. You can point to the line a pilot would fly, and it is open.
3. No part reads as a solid slab or a haystack. (Combwild's first draft was slabs: bigger cells, thinner walls and one
   sheet in place of two made it a comb. A ruffle of plates turning 24 degrees a step was a haystack; 10 made a ribbon.)
4. Plants and creatures can be seen from the flying line.
5. It looks like none of the shipped worlds and none of the other cells made here.

Most cells need three or four rounds. Show the person the pictures, not a description.

## 5. Write it into the game

```bash
python3 Tools/Build/cell_kit/cell.py write <key>            # assets, prefab, layout, Cell Selector entry; prints the budget
python3 Tools/Build/author_ecology_species_catalog.py       # the new plant configs get their network index
python3 Tools/Build/cell_kit/cell.py --check                # the ship gate: every cell equals its Python and is flush
```

`write` refuses a world that clips, enters the nucleus, favours a team, or overspends the collider budget, and works the
phase ladder out from the measured world and its grown cast. Never edit what it wrote; edit the Python and write again.
In Unity the world is `SpawnableAuthoredWorld`, which reads the layout file its prefab names.

Then run `/ship`. No Unity runs here, so say so, and give the person these hand tests: open Menu_Main, Toy Box, Cell
Selector, pick the cell; watch it build, fly the line, see plants stand on their ground and grow, see each creature,
watch the frame rate in the densest place.

## 6. Where a cell can be used

| Place | How it gets there |
|---|---|
| Toy Box, Cell Selector | `write` appends it to Menu_Main's `Cell.CellConfigs`. Nothing else to do |
| Arkway corridor | Reads the same list when `ArkwaySettingsSO.cellPool` is empty; otherwise add the cell config to the pool |
| Voyages | A location in the voyage content names a `CellConfigDataSO`. Satellite cells may build thinned |
| Arcade, arena | The mode's scene names its cell configs, one per intensity. A mode with its own track needs that track clear of the world, so start from the mode's skill (`/arcadegame`, `/arenagame`) |

Unreleased story stays out of the repository: a cell's name and description say what is seen and done, nothing more.
