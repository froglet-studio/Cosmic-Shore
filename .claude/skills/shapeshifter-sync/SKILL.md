---
name: shapeshifter-sync
description: Bring a NEW or RESHAPED fauna into the shapeshifter, so the game's shapeshifter can take every fauna's form - one command (Tools/Build/fauna_kit/shapeshifter/sync.py) that finds what is out of date, fits a mesh genome to each new or reshaped body, adds it to the corpus without moving any other, rebuilds the game's library, prefabs, species table and cell, and proves the result. Use on "/shapeshifter-sync", after ANY new creature spec, new shipped fauna, new colony or member part, or a change to a body's shape or prisms; on "add <fauna> to the shapeshifters", "the shapeshifter is missing <fauna>", "sync the shapeshifters", "update the shapeshifter library"; and whenever sync.py --check, corpus.py --check, unity_export.py --check or author_shapeshifter_cell.py --check fails. For what a shapeshifter does in the game use /shapeshifter; to make the body itself use /fauna-maker or /fauna-ladder first.
---

# Shapeshifter sync: every fauna is a form

A shapeshifter can be a fauna only when that fauna is a FORM in the game's library. The library is generated, so a
new fauna is one command away, and a fauna nobody synced is silently missing. Run this after every new or reshaped
body. It needs no Unity.

## The command

```bash
python3 Tools/Build/fauna_kit/shapeshifter/sync.py              # what is out of date (3 s)
python3 Tools/Build/fauna_kit/shapeshifter/sync.py run [procs]  # fix it
python3 Tools/Build/fauna_kit/shapeshifter/sync.py --check      # the gate (about a minute, fits nothing)
```

`run` does six steps and stops at the first that fails:

| step | tool | what it makes | time |
|---|---|---|---|
| 1 fit | `corpus.py fit` | a genome for every form with none, and again for every reshaped form | about 10 minutes a body a core |
| 2 add | `corpus.py add` | the new genome in the corpus's correspondence; no older genome moves | seconds |
| 3 export | `unity_export.py` | `ShapeshifterLibrary.bytes`: forms, prism seats, lines, paces, element sizes, colonies | under a minute; new lines are measured, about 5 minutes for many |
| 3b choices | `transitions/choose_reference.py` | which colony a crowd picks, as the lab answers it (bar B25): stale after any new colony | seconds |
| 4 mimic | `murmuration/fields.py build --stale` | for each new or reshaped COLONY, the solid shape a free swarm gathers into, in `ShapeshifterMurmurationFields.bytes` | seconds a colony |
| 5 author | `author_shapeshifter_cell.py` | prefabs, the species a shapeshifter can be converted to, the cell and its ladder | seconds |
| 6 prove | `shapeshifter_harness/run.sh` | the game's C# against the lab, every bar from B1 up | a minute (needs .NET) |

**Step 1 is slow. Stay in the turn until it ends** (a cloud session that goes idle is reclaimed and the fits, which
live in `/tmp/ss/fits`, are lost). With several new bodies give it cores: `sync.py run 3`. Fits are scratch; the
corpus (`fauna_kit/shapeshifter/corpus/`) is the record and is committed.

## What counts as a form

| the fauna | is a form when | you do |
|---|---|---|
| a kit species (`fauna_kit/specs/<name>.py`) with 1 to 20 prisms | always: `ladder.keys()` lists every spec | nothing but `sync.py run` |
| a shipped body that is not a kit species | it has `specs/shipped/<key>.py` and is in `ladder.SHIPPED` and `forms.SHIPPED_NAME` | add both, with the name its configs use |
| a body over 20 prisms | never as one body: it is a COLONY of one-crystal members (`/fauna-ladder`, colonies) | write the colony and its member parts; each part is a form |
| a population drawn as data (a swarm, a builder colony, the worm colony) | never: it has no one body | nothing; say so |

A form's NAME must be the name its game configs use (`Assets/_SO_Assets/Lifeforms/<Name> Fauna <Element>.asset`), or
the shapeshifter can take the form and cannot be converted to the species. `sync.py` prints both lists: the game's
fauna a shapeshifter can be, and under `NOT A FORM` any it cannot. **`--check` fails on a game fauna that is not a
form**, which is how a new creature that went to Unity without a sync is caught.

## What "reshaped" means

`corpus/bodies.json` holds a fingerprint of the mesh each genome was fitted to. Change a spec's limbs, girths or
membranes and its fingerprint changes: `sync.py` prints `RESHAPED`, and `run` fits it again. Without this the game
would show the old skin under the new prisms and nothing would report it.

Changing only a body's PRISMS (seats, sizes, a sting) needs no fit: steps 3 to 5 pick it up, and `unity_export.py
--check` is what fails until they run. Changing a spec's `"elements"` sizes is the same.

A body this checkout cannot build (a shipped creature whose model file is not checked out) keeps its recorded
fingerprint. In a sparse checkout, add `Assets/_Models/Fauna/` before judging a shipped body.

## A colony's mimic field

Free shapeshifters that hold a colony's recipe first swarm in that animal's shape, then merge. The shape is baked, one
field a colony. **A colony with no field is never mimicked, and a reshaped one is mimicked in its old shape; the game
reports neither.** `sync.py run` builds what is missing or old and `--check` fails on it.

```bash
cd Tools/Build/fauna_kit/shapeshifter/murmuration
python3 fields.py status                    # current, MISSING or OLD, for every colony
python3 fields.py build <key>               # the shape only; the entry keeps the recipe it had, a new one gets the balanced recipe
python3 fields.py sheet <key> out.png       # LOOK: from above, from the side, from ahead, at four phases of its beat
python3 fields.py train <key> [minutes]     # optional: search for its own recipe, kept only on a clear held-out win
```

- The balanced recipe works on shapes it never saw, so a new colony is good without training. Train the ones with thin
  parts or that a person says look ragged; 10 minutes on 4 cores.
- `train.js` optimises one number (overlap with the animal, minus strays and crowding). The search that made most
  of the shipped recipes was staged: overlap first, then thin parts with overlap held, then travel, and a recipe
  was kept only if nothing got worse. So look at the swarm (harness, then the game) before keeping a trained one, and
  do not retrain a shipped colony without a reason.
- Thin-spined animals (lionfish, mantis shrimp, seadragon) carry `roll: 1`, which lays members flat along a fin. A finer
  field was tried for them and made it worse.
- Two or three bodies cannot draw an animal, so a Big swarm waits for six (Garrett). Do not lower it.
- `bake_fields.py` rewrites the WHOLE bank from lab sources that are not in the repository. Use `fields.py`.

## Read the result before you commit

1. `sync.py run` ends with the gate's `OK`. If it ends `STOPPED at`, fix that step; nothing after it ran.
2. Look at the new form's lines: `python3 Tools/Build/fauna_kit/shapeshifter/unity_export.py --table | grep <Name>`.
   A new body should have a line down and a line up, or sideways neighbours. One with none is reachable only by the
   nearest-body fallback (it works, and it is a weaker change: say so).
3. Look at it. The lab page is the cheap way: rebuild it (`fauna_kit/shapeshifter/README.md`) and open the new form's
   line. A fit whose `body error` (printed by `add`) is over about 3% does not look like the body: fit again with
   more iterations (`ITERS=1400 python3 .../corpus.py fit`) before adding.
4. Run the gates in `/shapeshifter` section 6.
5. Commit together: the spec, `corpus/<Name>.npz`, `corpus/bodies.json`, `corpus/lines.json`, `corpus/pace.json`,
   `ShapeshifterLibrary.bytes`, `shapeshifter_harness/reference.json`, for a colony `ShapeshifterMurmurationFields.bytes`
   and `murmuration/fields.json`, and whatever step 5 rewrote (the species table
   and, when sizes changed, the cell's ladder). A commit with a new spec and an old library fails `--check`.

## What changes in the game when a form is added

- Free shapeshifters can be born as it, drift to it and step through it. No C# changes.
- If the species has game configs, it joins the species table: a shapeshifter resting on that form can be converted.
- The cell's standing volume moves a little (one more body in the draw), so the ladder may move by a step of 1,000.
  The generator prints the table; quote it in the hand-back with the collider line.
- A new COLONY of the Kaiju tier joins the kaiju the Shapeshifters cell can roll. Check the generator's kaiju table:
  its orbit radius, and its prisms inside one 200 u bubble (the collider gate).

## When it fails

| what you see | do |
|---|---|
| `NOT A FORM: <Name>` | its body is not in the ladder: see "What counts as a form" |
| `no mesh` during the fit | the spec does not build: `python3 Tools/Build/fauna_kit/fauna.py check <name>` |
| `the corpus is empty` | the corpus folder is missing from the checkout: restore `fauna_kit/shapeshifter/corpus/` from git |
| the harness fails B1 (a seat off the skin) or B2 (a count with no body) | a body lost its last sibling at a prism count, or a prism sits far from the skin: fix the spec, not the harness |
| the harness fails B3 or B6 | the C# decoder and the lab disagree: someone changed one of them. Read `/shapeshifter` section 2 before touching either |
| `guid ... has 0 owners in the repository` | the new species' assets are not tracked yet: `git add` them (no commit needed) and run again |
| `author_shapeshifter_cell.py`: "the donor moved" | `QuadFish.prefab` changed: follow it in the generator |
| `... exceed 1200` | a kaiju is too dense near one point for the collider budget: thin that colony's layout (`/fauna-ladder`), never raise the budget |
| a fit is killed part-way | run `sync.py run` again: it fits only what is still missing |

## Rules

- Never hand-edit the library, a corpus file, a generated prefab or a generated config.
- Never re-match the whole corpus to add a form (`shapeshifter.py match`): it moves every genome, so every line and
  pace in the game changes. `corpus.py add` exists so that one new form moves nothing else.
- Do not edit the law files (`celestial.py`, `organic.py`, `elements.py`, `spindle.py`, `silhouette.py`, `_kit.py`);
  they are Garrett's.
- Froglet Compute is paused: fit locally.
