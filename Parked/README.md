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
| Have a cell played | `python3 Tools/Build/cell_kit/cell.py list <key> ...`: moves it into `Assets/` and into the lists, with the waiting species it names |
| Fix a branch whose cells are in the wrong place | `python3 Tools/Build/cell_kit/cell.py park` (it stages the moves), then commit |
| Finish a merge that left unmerged paths in here | `python3 Tools/Build/cell_kit/cell.py park --resolve`. **Never `git add -A` them** |
| Check | `python3 Tools/Build/cell_kit/parked.py --check` (the guard and the ship gates run it) |

**A branch cut before 2026-12-30** has its cells under `Assets/`. Git merges it with the trunk without a conflict and its checks
were green before the change, so nothing but the guard's check on the merged tree notices: take the trunk in and run `cell.py park`
before the branch is merged. A branch that added or deleted files inside cells that already waited (a recast) gets thousands of
"file location" and "rename/delete" conflicts here instead; git leaves the deleted files on disk, and `git add -A` commits them
back with nothing to notice it but `cell.py --check <key>`. `park --resolve` keeps what the branch added and removes what it deleted
or renamed away. It touches only paths under `Parked/`: a conflict on a hand-made cell or prefab under `Assets/` stays yours.

**A tool that sweeps `Assets/_SO_Assets/Cell Configs` does not see a waiting cell** (the lifeform heart sizer is one). After a
canonical species changes, `cell.py --check <key>` names the waiting cells that grow it and `cell.py write <key>` rewrites them.
Kit code never spells a cell's path: it asks `cell.layout_path(m)` or `parked.find(...)`.

Do not move a cell by hand, do not open this folder in Unity, and do not list every waiting cell to "get them in": each listed
cell is about fifteen files in every editor's import and a world in the build. Which cells are listed is a person's decision.

A cell is still held to its Python while it is here: `cell.py --check <key>` reads it from this folder.
