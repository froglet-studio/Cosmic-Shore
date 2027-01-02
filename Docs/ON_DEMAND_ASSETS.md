# Lists that load on demand

A few lists name every world or every creature in the game. Each was a list of references, and Unity loads a referenced
asset, and everything that asset references, together with the object that holds the list. Since 2026-12-28 these
lists hold KEYS, and a world or a creature loads when it is picked, spawned or sent by the host.

**Status 2026-12-28: compiled, not yet run.** The game assembly and the editor assembly (editor scripts and EditMode
tests included) compile with Unity's own compiler, references and defines, run outside the editor (0 errors each). The
game scripts also compile against the Amoebius engine, and the ecology sync harness passes (119 of 119). No compile
inside the editor, no EditMode test, no Amoebius run and no boot of the game has been made. The editor checks are in `Docs/UNITY_VERIFICATION_CHECKLIST.md` under the same date.

## Why

On Ys-work the game stopped at "creating session", between 36% and 41% of the loading bar, for a normal sign-in and for
a guest. That span of the bar is the main menu's scene loading (`AuthenticationSceneController.LoadMainMenuNetworkedAsync`
loads `Menu_Main` before the Relay host starts). Measured from the files, by following every reference from the scene:

| What the menu reached | Files | Size |
|---|---|---|
| 28 December, before this change (573 worlds, 1,111 creatures) | 43,552 | 3,281 MB |
| 28 December, after this change | 8,885 | 385 MB |

The file count is what the scene references, not what Unity holds in memory, and no load time was measured in a build.
`Tools/Build/cell_kit/fly.py` had already recorded the same cost in Amoebius on 26 December: 24,700 meshes, over ten
minutes and 11 GB before a flight began.

## The lists

| List | Held by | Was | Is now | Written by |
|---|---|---|---|---|
| The menu Cell's worlds | `Menu_Main.unity` | 573 references in the scene | `Menu Cell Catalog.asset` (keys) | `author_cell_catalog.py` |
| The voyage Cell's worlds | `Voyage.unity` | 564 references in the scene | `Voyage Cell Catalog.asset` (keys) | `author_cell_catalog.py` |
| Every creature, for the network | `EcologySpeciesCatalog.asset`, held by every scene | 1,111 references | keys (`faunas`) | `author_ecology_species_catalog.py` |
| The Spawn Matrix's creature rows | `Toy_SpawnMatrix.asset`, reached from `Resources/Toybox.asset` and `Codex.asset` | 540 rows of references | `ElementKeys` | `author_spawn_matrix_roster.py` |
| What a shapeshifter can become | `Shapeshifter Shapes.asset`, reached from six worlds | 2,028 references | `ElementKeys` (since 2026-12-30) | `author_shapeshifter_cell.py` |
| The worlds a mode can be played in | `Resources/WorldLibrary.asset`, loaded by the menu's Cell | 550 references | `ConfigKey`, `ConfigName`, `CellName` | `cell_kit/arenas.py` |

Plants stay references: a flora config and what it references is small. An arcade scene's Cell still lists its four
intensities or its course variants by reference in `CellConfigs`; that is a handful, and it is meant to load with the scene.

## How a key becomes an asset

- A key is the asset's guid.
- `Tools/Build/on_demand.py` writes one small handle per key, `Assets/Resources/OnDemand/<guid>.asset`
  (`OnDemandAssetSO`), which references the asset. Nothing references a handle, so nothing loads it.
- `OnDemandAssets.Load<T>(key)` loads the handle through `Resources.Load` and returns its asset. It remembers what it
  loaded until the next scene unloads.
- `OnDemandList` is the serialized list: `keys` and `names`, slot for slot. `At(index)` loads; `IndexOf(asset)` finds
  the slot of an asset that is already in memory by its name, then confirms by reference.

An index means what it meant before. A cell config's index is its id on the network (`CellNetworkSync`), and a
creature's index is its id in the ecology sync, so every list is append-only. A slot whose asset was deleted keeps its
key and loses its name, and reads as nothing.

## What reads a list without loading it

A catalog copies what a list has to show: the config's file name, its `CellName`, whether it lays an environment, is a
bare canvas, is the boot world or is the crystal wormhole, and its membrane's radius (`CellListing`). The Cell finds its
boot world, the Cell Selector draws its rows, and a corridor of cells counts and orders its worlds from that copy. A
world's config is loaded when the cell becomes it, when its preview is opened, or when a corridor stands it.
`CellCatalogTests` holds the copy equal to the loaded config.

In code: ask the Cell through `ConfigCount`, `ListingAt(i)`, `ConfigAt(i)` and `ConfigIndexOf(config)`
(`Cell.ConfigList.cs`). `Cell.AvailableConfigs` is only the by-reference list and is empty for a cataloged cell.

**Ask whether, before asking which.** A question asked every frame must not load. `ShapeshifterLibraryAsset.HasSpecies`
(and `ShapeshifterFauna.IsConvertible`) answer from the keys; `SpeciesFor` (`ConvertibleTo`) loads one species, when a
shapeshifter is made into it.

**One reference undoes a key.** Until 2026-12-30 `Shapeshifter Shapes.asset` held its species by reference, so previewing
or picking any of six worlds (Shapeshifter, Showcase, Kraken, Moth Court, Siphonophore, Volvox) loaded about 29,700 files
in one frame: the 16.5 s freeze of `gradi-20261228_215328` (Docs/PartySystem/BUGS.md, B45). Volvox now brings 112 files
(14 MB) the menu does not already hold, from 29,742 (2,279 MB).

## Working with the lists

| You did | Run |
|---|---|
| Made a cell with the cell kit | nothing new: it waits in `Parked/`, outside the project; `cell.py list <key>` moves it into `Assets/`, appends it to both catalogs and writes its handle |
| Changed a listed cell's `CellName`, `BootDefault`, `EnvironmentPrefab`, `MembranePrefab` or spawn profile | `python3 Tools/Build/author_cell_catalog.py` |
| Added or deleted a creature config | `python3 Tools/Build/author_ecology_species_catalog.py` (deleting one now needs this run: its slot loses its name) |
| Changed the Spawn Matrix roster | `python3 Tools/Build/author_spawn_matrix_roster.py` |
| Merged a branch that still lists worlds in the scene | `python3 Tools/Build/author_cell_catalog.py`: it moves the list out again, and the scene's order wins |
| Any of the above, or a handle is reported missing | `python3 Tools/Build/on_demand.py` |

Ship gates: `author_cell_catalog.py --check` fails when a freestyle scene's Cell lists configs by reference again, when a
listing has drifted from its config, or when a slot moved; `on_demand.py --check` fails when a key has no handle or a
handle has no key.

## Not done

- bleeding-edge has the same lists by reference.
- The handles are under `Resources`, so a player build includes every listed world and creature, as it did before.
  This change is about what loads when, not about build size.
