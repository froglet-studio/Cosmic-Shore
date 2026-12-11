# How work moves through the Loop Atlas

The atlas is a tool for proposing, planning, inspecting and developing the game, not only a picture of it (Garrett,
2026-11-19). Each layer of the map is a kind of work. The words used here (layer, step, enact, build order, Board,
atlas database, workbench) are defined in `GLOSSARY.md`.

| Layer | Holds | Changing it is | Who changes it |
| --- | --- | --- | --- |
| **Proposed** | Suggestions, insights, fills for holes: what could be. | **Brainstorming** | The Propose role and up, Claude included. Cheap and reversible. |
| **Planned** | What the team decided and has not built. | **Planning** | The Plan role and up, and the area's owner where it has one. |
| **Current** | What the game is today (data key `now`). | **Development** | Enacted by the Initiate role (the core team), then only by building. Current changes when the game changes. |

Roles (View, Propose, Plan, Initiate), the roster and what enforces them on claude.ai and on the website: `ACCESS.md`
and `model/access.yaml`.

An idea **graduates** upward: Proposed, then Planned, then Current. Reaching Current does not just edit text: it opens a
**build order**, and the build order is closed when the game has the change. That is how the atlas goes straight
into development.

```
 brainstorm             planning                 development
 Proposed  ── plan ──>  Planned  ── enact ──>  build order ── start ──> building ── done ──>  Current
    ^  |                                  (queued)                                          (rewritten)
    |  └─ drop (reason kept)                 └─ drop (reason kept)
    └─ propose (anyone, any time; holes too)
```

**Enact** is the step's name on the pages and in this guide; the CLI calls it `develop` (`enact` is an alias) and the
database stores it as `step: develop`. Enact can also take an idea straight from Proposed when the owner says so. A
hole's proposed fill graduates the same way (`plan <loop> --hole N`).

## The steps

Every step is one command. Each rewrites the loop's YAML, appends one line to `ledger.jsonl` (date, step, loop, who,
what), and rebuilds `model.json` and `BOARD.md`. `BOARD.md` is the atlas as a work board: build orders, decided plans,
open proposals, holes and the latest moves.

| Step | Command | What it does |
| --- | --- | --- |
| Brainstorm | `loop_atlas.py propose <loop> --note "..." --by <who>` | Writes the loop's Proposed layer. Claude may run it. |
| Plan | `loop_atlas.py plan <loop> --by <person>` | Moves the proposal to Planned (`plan.s: decided`). `--hole N` plans a hole's fill instead. |
| Enact | `loop_atlas.py enact <loop> --by <person>` (or `develop`) | Opens a build order (`build.s: queued`) with the plan as what to build. |
| Start | `loop_atlas.py start <loop> --branch <b> --by <who>` | The build order is being built on that branch. |
| Done | `loop_atlas.py done <loop> --by <person> [--note "..."] [--status built\|part\|signed]` | The game has it: Current is rewritten, the build order closes, a plan that was exactly this build is cleared. |
| Drop | `loop_atlas.py drop <loop> --why "..." --by <who>` | Removes a proposal or a build order; the reason stays in the ledger. |

The proposals P1 to P12 move the same way (`plan P5`, `enact P5`, `start P5`, `done P5`), through `stage`:
proposed, planned, building, current, or dropped.

`plan`, `enact` (`develop`) and `done` refuse `--by Claude`: they are decisions, and the person who made one is the one named.
A session that records a decision names the person whose word it was.

A brand-new loop (not an edit to an existing one) is added by hand to the right `model/loops/*.yaml` with `in: x`
and a `prop`; from there it moves like any other.

## Beyond the loops: product work in any area

The same steps run any kind of product work, not only gameplay loops. `model/items.yaml` holds **items** in areas
(Game, App, AI, Art and sound, Launch, Tooling; add an area there when one is missing). An item has the loop's
layers (`prop`, `plan`, `now`, `build`, `holes`) and an optional `loops` list of the loops it serves. A new idea is
`loop_atlas.py idea <id> --area <area> --name "..." --note "..." --by <who>`: it starts on Proposed only, and from
there `plan`, `enact`, `start`, `done` and `drop` take an item id like a loop id. An idea dropped before it was
planned leaves the file.

## From the map: anyone asks, the owner decides

The map's **Board** view (https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw) is the easy way in, with no CLI and no
repo: it lists every build order, plan and proposal (loops, items and P1 to P12), with an area filter.

| Who | Can do on the map | Stored in |
| --- | --- | --- |
| View | Reads; copies prompts | nothing |
| Propose | **+ New idea** in any area; a note or suggestion on a loop's card; **Ask to plan / build / drop** anything | `requests`, `notes` (the atlas database) |
| Plan | **Plan** and **Drop** a proposal at once; **Approve** or **Decline** what others asked to plan | `moves/<your id>` (signed), or `decisions` for an editor of the page |
| Initiate (the core team) | Also **Build** (enact) and drop a build order | the same |
| An editor of the page | Accept or decline a suggestion | `verdicts` (editors only) |
| The steward session | Puts it into the model and marks it; skips what the author's role does not allow | `applied` (editors only) |

A loop's card on the map has the same buttons under "Move it along". Brainstorming needs nobody's yes, so ideas and
accepted suggestions from the Propose role and up go in as they are; planning and building come only from `decisions`
(editors) and signed `moves` (only their author writes them), each within its author's role, and the steward names
that person in the ledger. Nothing a request says is a decision.

## Vessel reworks: edit a vessel's ability matrix

Garrett, 2026-12-08: "I want to be able to zoom into a vessel and edit its ability matrix, which then send off the
correct prompts to begin reworking a vessel according to those changes."

The map's **Vessel workbench** (`vessels.html`, opened from the switcher's tab bar or the "Edit the <vessel>'s ability
matrix" button on any vessel or ability card) shows one vessel's matrix: its five elements against ability, what it
does, trigger, what more of the element changes, loop shape, level-5 upgrade and what the upgrade does. Pick a layer:
Current is the game, Planned lays planned and enacted reworks over it, Proposed lays proposals over that.

| Button | Who | Writes | What happens |
| --- | --- | --- | --- |
| **Propose** | the Propose role and up | `requests` `{step: rework, vessel, changes, name, note}` | Next steward run adds it to `fleet/<Vessel>.yaml` `reworks` as `proposed`. |
| **Plan it** | the Plan role and up | the request, plus `{step: plan, target: rw-<vessel>-<id>}` in `moves/<your id>` (`decisions` for an editor) | It goes in as `planned`; its work order is written to `reworks/<id>.md`. |
| **Enact: start the rework** | the Initiate role | the request, plus `{step: develop}` the same way | A Claude Code session starts at once in the presser's account, applies it and builds it, live in **Builds** ([LIVE_RUNS.md](LIVE_RUNS.md)); without Claude Code Remote it goes in as `building` with a queued build order for the steward. |
| **Copy the prompts** | anyone | nothing | The whole prompt (or one work order) on the clipboard, to start the build now in your own session. |

A rework's id is `rw-<vessel>-<last six letters of the map request id>`, so the page and the steward agree on it.
The prompts come from `model/rework.yaml`: an intro plus one work order per area the change touches (design docs,
actions and ability map, names, icon, Fleet Codex, AI genes, the atlas), each naming its skill. `loop_atlas.py done
rw-...` in the build's PR rewrites the vessel's Current kit from the change. Steps by hand:
`loop_atlas.py propose-rework <Vessel> --changes '{"Mass": {"ability": "Bastion"}}' --by <who>`, then
`plan|enact|start|done|drop rw-...` as for a loop; `vessel_rework.py prompt rw-...` prints the prompts.

## Live runs: press, watch it build, fly it

Enact on the atlas starts the build at once and the map shows it live until a person can fly it and sign it off:
[LIVE_RUNS.md](LIVE_RUNS.md). The steward run below still sweeps up everything else.

## The steward run

A scheduled Claude session (daily) keeps the atlas moving; the `/loop-atlas` skill's "Steward run" is its routine:

1. Exports the map's database and runs `loop_atlas.py gather` then `apply`: every decision and idea since the last
   run lands in the YAML through the steps above, each logged with its map id (`ref`) so nothing applies twice.
2. Brainstorms: reads what changed in the repo since its last run (design docs, playtest notes, the Code Atlas, the
   drift `report`) and adds at most five proposals or holes where it finds a suggestion, an insight or a gap.
3. Opens one pull request against `Docs/LoopAtlas/` with all of it and marks each map entry `applied` with the PR,
   so the Board shows "in PR #n".
4. Takes at most one queued build order into development: if its lane is free, `start` on a new branch, build it with
   the area's skill and open a **draft** PR that also runs `done`. A person signs off and merges.
5. Republishes the map when the model on `bleeding-edge` differs from the published page.

## Development: what a build order means for the game

- A build order is the atlas asking the game to change. The session that takes one runs `start` with its branch,
  builds the change in the game through the area's own skill and rules (`CLAUDE.md`: swim lanes, approvals, the
  verify rule), and runs `done` in the same PR that lands the change, so the atlas and the build merge together.
- The other way round counts too: a PR that changes a loop in the game without a build order updates that loop's
  `now` in the same PR (`done` needs a build order; for this case edit `now` by hand). Changing the game is changing
  Current.
- A build order that is not worth building after all is dropped with the reason, never left to rot. `BOARD.md` shows
  how old each one is.

## Inspecting

- `loop_atlas.py report`: drift, such as source docs that no longer exist or a timescale outside its tier. These are
  things to look at, not errors. A loop under development (Activation today) can sit outside its tier while it takes
  shape.
- `BOARD.md`: where every idea stands.
- The map: https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw, rebuilt from the model with
  `loop_atlas.py build --html <file>` and republished to the same URL after a model change merges.

## Two ways between genes and loops

The atlas and the AI search feed each other (Garrett, 2026-11-21: "if you inform each other two ways we get the most
potential benefit"):

- **Loops to genes.** Every combo's `gene` seeds a behaviour of its vessel's genome. `gene_search.py run` trains each
  vessel and element, keeps an archive of distinct, comparably effective behaviours, builds the I1-I4 ladder from it
  and writes the fixed AI pool (`genes-out/pool.json`) that arena balancing races against.
- **Genes to loops.** A chain of the vessel's verbs that the search keeps and no combo names is a candidate loop, and
  so is a strategy the arena balancing project or any other search observes (`discover-in/`). `gene_search.py
  propose` writes the best onto the Proposed layer as combos with genes; from there they move like any proposal.
- **Balancing to genes and back.** The balancing project writes its proposed tuning to `balance-in/<arena>.json`;
  `gene_search.py retrain --balance` re-searches the touched vessels and reports each new plateau and whether a vessel
  collapsed to one behaviour (`genes-out/retrain-<arena>.json`). Never balance a vessel whose pool entry has not
  plateaued (`Docs/ElementalAbilitySystem/SILENCE.md` section 6).

## Claude keeps proposing

Claude stays on top of the Proposed layer: wherever a session finds a suggestion, an insight or a hole (in a design
doc, a playtest note, a note left on the map, the analytics, an AI run), it runs `propose`, or adds a hole, in a PR
against this folder. The `/loop-atlas` skill holds the routine. Proposals are cheap; graduating them is the owner's
call.
