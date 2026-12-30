# Parked: cells that wait to be listed

<!-- doc-summary: Where a cell-kit cell's generated files are kept while no list names the cell: outside Assets/, so Unity does not import them. The rule, the commands, and what never to do by hand. -->

This folder holds the generated files of every cell-kit cell that **waits** (`Tools/Build/cell_kit/waiting/<key>`): written,
checked, and in no list, so nothing in the game can load it yet.

**Why it is not under `Assets/`.** Unity imports every file under `Assets/` on every collaborator's machine, whether or not a
scene, a menu or a `Resources` file reaches it, and it imports `.asset` and `.prefab` files one at a time. On 2026-12-28 the
waiting cells were 126,860 of the 257,000 files under `Assets/`, with 30,000 to 55,000 more arriving a day: ten to twenty
minutes in the editor after every pull, for worlds nobody could open. Unity does not look outside `Assets/`, `Packages/` and
`ProjectSettings/`, so here they cost the editor nothing.

**The layout mirrors `Assets/`**, so a path is never longer than it was and listing a cell is a move, not a rewrite:

```
Parked/_SO_Assets/Cell Configs/<NAME> Cell/      the layout, the plant configs, the spawn profile, the cell config
Parked/_SO_Assets/Cell Configs/<NAME> Cell.meta  the folder's own .meta
Parked/_Prefabs/Spawnables/SpawnableAuthored<NAME>.prefab (+ .meta)
```

The `.meta` files travel with their files. They are what keeps every guid the same when the cell moves into `Assets/`, so
never delete one, and never let Unity write new ones.

**The rule** (`Tools/Build/cell_kit/parked.py`): a cell's files are under `Assets/` once any list the game reads names it (a
cell catalog, the world library, an on-demand handle), and under `Parked/` while it has a marker and no list names it.

| You want to | Run |
|---|---|
| Make a cell | `python3 Tools/Build/cell_kit/cell.py write <key>`: it writes here |
| Have a cell played | `python3 Tools/Build/cell_kit/cell.py list <key> ...`: moves it into `Assets/` and into the lists |
| Fix a branch whose cells are in the wrong place | `python3 Tools/Build/cell_kit/cell.py park` |
| Check | `python3 Tools/Build/cell_kit/parked.py --check` (the guard and the ship gates run it) |

Do not move a cell by hand, do not open this folder in Unity, and do not list every waiting cell to "get them in": each listed
cell is about fifteen files in every editor's import and a world in the build. Which cells are listed is a person's decision.

A cell is still held to its Python while it is here: `cell.py --check <key>` reads it from this folder.
