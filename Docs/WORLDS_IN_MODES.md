# Playing a mode in any world

Garrett's goal for the showcase cells (2026-12-21): dozens of them, usable in voyages, arena, arcade and toybox. This is
how a cell made with the cell kit (`/cell-maker`) gets into all four, and what decides whether a mode can take one.

**Status 2026-12-24: played in Amoebius, not yet opened in Unity.** The launch panel's line was clicked and Broadside
loaded in the first seventeen worlds with pilots starting clear; Brood Rush ran in Nautilus; a voyage to Lastlight passed Plumes
in open sea and stood Thistledown whole (3,918 prisms). The voyage needed a temporary patch: Amoebius copies a live cell's
private fields when it clones it (Unity does not), so there a voyage's cells believe they are already built and lay no
scenery, old worlds included. That gap is the engine's (`EngineCompat.CloneHierarchy`) and is still open.

## What a new cell has to do

Nothing. `python3 Tools/Build/cell_kit/cell.py write <key>` makes the cell, which then waits in `Parked/` (outside what Unity imports),
and `cell.py list <key>` moves it into `Assets/` and offers it in every place below; `cell.py --check` fails if one of them lost it.

| Place | Where it is listed | Who chooses it |
|---|---|---|
| Toy Box Cell Selector, Arkway | `Assets/_SO_Assets/Cell Catalogs/Menu Cell Catalog.asset`, which `Menu_Main`'s Cell reads | the pilot |
| Voyages, open sea | `Assets/_SO_Assets/Cell Catalogs/Voyage Cell Catalog.asset`, appended at the end | the day and the lane, by `VoyageRules.Corridor` |
| Voyages, a location's own world | `"world": "<CellName>"` on the location in `Docs/Voyages/voyage_slice.json` (optional) | the author |
| Arena and arcade | `Assets/Resources/WorldLibrary.asset` (`WorldLibrarySO`) | the host, on the launch panel |

## Voyages

- A location used to name its world by its place in the pool, counted round when the pool was shorter, so adding a cell
  would have moved thirteen of them. Those thirteen now name their world, and a name wins over the index. The first
  thirteen locations keep the worlds they had.
- Open-sea cells are drawn from the whole pool, so a voyage flown before and after this change meets different open sea.
- **Kit worlds are laid whole.** A voyage lays one prism in four of every world (`ArkwaySettingsSO.prismStride`), which
  suits a generated world of 34,000 to 41,000 prisms and turns a jellyfish of 1,700 into a scatter of dots. A kit world is
  thinned only until it weighs what the heaviest world weighs thinned (`PrismLayDecimation.StrideFor`, 11,000 prisms). All
  of them are under that. The mode preview follows the same rule. `cell.py write` says so when a new cell is over.

## Arena and arcade

The launch panel's preview has a line in its top left corner: `<  World  Home arena  >`. The arrows go round the mode's
own arena, "Surprise me" (the server draws one as the match starts) and every world. The preview stands the pick.

- **The default is the mode's own arena, always.** The pick is the host's, kept per mode until the game closes. A weekly
  challenge, the first-steps path and a Maelstrom round play the mode's own arena. AI training is therefore unchanged.
- The server settles the world once (`GameDataSO.DrawWorld`) and sends it with the game config (protocol 58). A guest's
  cell waits for it before building. "Play again" keeps the pick, and draws again under "Surprise me".
- A guest's launch panel does not show the pick yet: the guest finds out as the world loads.
- A guest forgets the last match's world when a new match's controller spawns (`ForgetHostConfig`), so a rematch
  waits for the host's pick like a first match.
- A replay records the config's name and stands the same world: in the menu's picture (`ReplayArenaStage`) and in WATCH, which
  pins it for the launch (`WorldOverride`).

### Which modes

A mode is listed (`MODES` in `Tools/Build/cell_kit/arenas.py`) when its arena is cover and no rule of the mode reads it.

| Mode | How it plays there |
|---|---|
| Broadside, Dog Fight, Dustup, Flitstrike, Larder, Pod Hunt, Shockfront, Grizzly Charge | They share the Boneyard, "cover, never an objective". The world comes whole, with its own plants and creatures, and is the same at every intensity; the AI, crystals and element ladder still follow the intensity |
| Brood Rush | Its score is its fauna clock, so it keeps its own creatures and has no plants (`KeepsOwnLife`): only the world's structure stands, and the phase ladder is raised by what the structure weighs. The nucleus is empty in every kit world, so the claim is untouched |

Not listed, and why: races and gate courses (the course is the arena); the wars of remaining volume, Tapestry, Palisade,
Windrow and Honeycomb (a world's own coloured prisms would count); Joust and Scurry (Joust stands its own structure and
hand-placed starts, Scurry's crystals fill a half-size nucleus); every mode whose field is its objective (Rampage, Salvo,
Harvest and the rest).

### Where pilots start

These modes stand pilots on a ring 700 units out, which in a kit world can run through the scenery. For 1 to 9 pilots
`arenas.py` turns the ring, and moves it in or out only if turning is not enough, until every pilot has 36 units of room
round them and along the first 120 units ahead. The result is stored with the world and re-measured by `--check`. The
ring may come in to 400, just outside the nucleus: Rose is packed with petals from 452 outwards, so most of its matches
start in the open heart of the bloom.

## To test in Unity

The list is in `Docs/UNITY_VERIFICATION_CHECKLIST.md`, "Kit worlds in voyages, arena and arcade".

## Watch

- A kit world is wider than the Boneyard: its cover stands 416 to 1,176 units out round an empty core, where the Boneyard's
  is inside 520. Duels should start in the open core and spill outwards. The combat numbers are not retuned for it.
- In Brood Rush the tadpoles can graze the borrowed structure, as they graze everything outside the nucleus. A structure
  weighs millions, so once some is eaten the cell will rarely leave its calm phase. The brood clock does not read the phase.
