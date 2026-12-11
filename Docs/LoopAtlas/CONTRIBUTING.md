# Adding to the Froglet Atlas

Garrett, 2026-12-09: the atlas should become "the full featured holistic hub for all tools, activity, etc. that we
need. we need the terminology so others can work on this and add their features and tools too."

This is the guide for anyone (a person or a Claude session) who wants to add something to the atlas. The words are
defined in [`GLOSSARY.md`](GLOSSARY.md); use them in page labels, docs, commits and prompts. The view contract is
[`VIEWS.md`](VIEWS.md); how work moves through the layers is [`PROCESS.md`](PROCESS.md). The `/froglet-atlas` skill
walks a session through this guide.

## What you can add

| You want people to... | Add a | Where | Guide |
| --- | --- | --- | --- |
| See a new slice of the studio (a tree to zoom through) | **view** | `Tools/Build/froglet_atlas/views/<view>.py` | [Add a view](#add-a-view) |
| Colour or size any view by a number | **lens** | in a view generator, `View.lens_add()` or a record's `m` | [Add a lens](#add-a-lens) |
| See activity from outside the repo (Notion, analytics, a service) | **snapshot** feeding a view | `Docs/LoopAtlas/views-in/<source>/` | [Add an activity source](#add-an-activity-source) |
| Change a thing from the atlas and send the work off | **workbench** | `Docs/LoopAtlas/page/<thing>.template.html` + a Python writer | [Add a workbench](#add-a-workbench) |
| Find a tool, skill or workflow from the atlas | nothing: the Tools view finds it | `.claude/skills/`, `Tools/Build/`, `.github/workflows/` | [Add a tool](#add-a-tool-or-skill) |
| See the thing itself at the right zoom depth (its silhouette, icon, art, model) | **depiction** | `Docs/LoopAtlas/model/depictions.yaml` | [Add a depiction](#add-a-depiction) |
| Use a new word | **term** | `Docs/LoopAtlas/glossary.yaml` | [Add a term](#add-a-term) |
| Teach a concept of the game (with examples and a test) | **concept** or **fact** on the Onboarding view | `Docs/Onboarding/concepts.yaml` | [`Docs/Onboarding/README.md`](../Onboarding/README.md) |

Before you start: `/swimlanes` (the atlas lane is `loop-atlas`, owner Garrett) and
`python3 Tools/Build/who_works_where.py query Docs/LoopAtlas Tools/Build/froglet_atlas`. Several sessions work on the
atlas at once; say in your PR which views or pages you touched.

## The checks every addition passes

```
python3 Tools/Build/froglet_atlas self-test     # the checks refuse what they must
python3 Tools/Build/froglet_atlas check         # every view builds and validates; GLOSSARY.md matches glossary.yaml
python3 Tools/Build/froglet_atlas terms         # phrases to avoid in the atlas's docs, pages, tools and skills
python3 Tools/Build/froglet_atlas build --html /tmp/fa   # then open /tmp/fa/index.html
```

CI runs the first two (`.github/workflows/froglet-atlas-check.yml`). A change to the loop model also runs
`python3 Tools/Build/loop_atlas.py --check`.

## Add a view

1. Pick the view's id (one lower-case word) and the kinds of node it holds. Reuse canonical ids from `VIEWS.md`
   section 2 so your nodes join the ones other views already show (a vessel is `V:<Vessel>` everywhere, a person
   `P:<Name>`, a file `f:<path>`). A new kind of thing gets a new prefix, added to that table in the same PR.
2. Write `Tools/Build/froglet_atlas/views/<view>.py` with `def build(ctx) -> froglet_atlas.View`. The smallest one in
   the repo to copy from is `views/terms.py`; `views/tools.py` shows groups and relations at scale.
   - `fa.View(id, name, root, order=, blurb=, kinds=, rels=, src=)`: the view, its tab name, its root node.
   - `v.add(id, kind, name, parent, d=, f=, m=, ly=, st=, who=, t=, path=, url=, body=)`: a node (fields: `VIEWS.md`
     section 3). Write `d` as one or two plain sentences of what it is or does.
   - `v.bucket(parent, key, name)`: a **group**, only to keep a crowded container readable. Name it by what is in it
     (an element, a family, a month), never by an alphabetical range.
   - `v.rel(a, name, b)`: a relation (section 4 lists the names); the build writes the reverse end.
   - Read the repo through `ctx` (`ctx.read`, `ctx.yaml`, `ctx.json`, `ctx.git`, `ctx.model`, `ctx.snapshot`). Never
     write files; never reach the network.
3. Add the view to `VIEWS.md` section 9 (one row).
4. Run the checks. `build --html` and look at it: can a person who has never seen it tell what each container holds?
5. The view appears as a tab once the atlas is republished (`/loop-atlas` section 6).

## Add a lens

A lens is a number (or a category name) per node that colours (and with "size" ticked, sizes) every circle. Two ways:

- Put the number on the record as a measure: `v.add(..., m={"commits": 12})`. Any `m` key is a lens with no more work.
- Or write a lens file from the generator: `v.lens_add(id, name, values={node id: number}, unit=, kind="number"|"date"|
  "category", rollup="sum"|"max"|"mean"|"latest"|"share"|"none", scale="linear"|"sqrt"|"log", by={node id: {"P:<name>": n}},
  categories=[{"name": ..., "family": "jade", "d": ...}])`. A category lens gives each node a name instead of a number
  (copy `measurable` in `views/data.py`): name its categories in order with a colour family each, and use
  `rollup="share"` so containers show the share of each.
  Key values by canonical ids (a path-keyed lens, `f:`/`d:`, also reaches every node with that `path` or a `code`
  relation). `VIEWS.md` section 7 has the file.

When the number is a size (time spent, lines, players), tell the reader to size by it in the view's blurb: size is
the obvious reading of a quantity, colour is for comparing.

## Add an activity source

Data from outside the repo (Notion, analytics, a dashboard, another service) never comes in at build time:

1. Write a fetcher beside the others (`Tools/Build/froglet_atlas/fetch_<source>.py`) that writes JSON into
   `Docs/LoopAtlas/views-in/<source>/`, plus a `README.md` there saying how and when it was fetched.
2. Commit the snapshot. Never commit secrets, tokens, or personal data beyond the names in `Docs/TEAM.json`.
3. Read it from a view generator with `ctx.snapshot("<source>")`, or drop a ready-made `view.json` + `records.json`
   in that folder (the build picks those up as a view of their own).

## Add a workbench

A **workbench** is a page of the atlas where you change one kind of thing (a vessel's ability matrix today) and send
the change through the layers: **Propose**, **Plan** and **Enact**, each shown only to the roles that may take it
(`ACCESS.md`), with the prompts
that build it. The Vessel workbench (`vessels.html`, `PROCESS.md` "Vessel reworks") is the one to copy.

A workbench must:

1. **Edit the model, not the game.** What it changes is a field set in the YAML (for vessels, `model/rework.yaml`
   lists the fields; reworks live in `fleet/<Vessel>.yaml`). Add a field list for your thing the same way.
2. **Write only to the atlas database, in the existing shapes.** Propose = a `requests` row with a `step` naming your
   thing (vessels use `step: rework`). Plan and Enact = the same request plus `{step: plan|develop, target: <your
   id>}`, written with the page's `recordMove` (a `decisions` row for an editor, the author's signed `moves/<id>` for
   anyone else). Ask `mayDo(<step>)` before showing a button; a step `access.yaml` does not list needs Initiate. No
   new collections and no new database rules: the atlas's capability rules in `PROCESS.md` stay as they are.
3. **Give every change a stable id** both the page and the steward compute the same way (vessels:
   `rw-<vessel>-<last six letters of the request id>`).
4. **Teach the steward.** `loop_atlas.py gather` turns your request rows into steps and `apply` writes them into the
   model; add a `propose-<thing>` step beside `propose-rework` so it can also be done by hand.
5. **Make the work orders.** An enacted change becomes an intro plus one work order per area it touches, each naming
   the skill that builds it, written to `Docs/LoopAtlas/<things>/<id>.md` (vessels: `reworks/<id>.md`, text from
   `model/rework.yaml`). The page's Copy button copies the same text, so anyone can start the build in their own
   session.
6. **Show the three layers** the way the Vessel workbench does: Current is the game, Planned lays planned and enacted
   changes over it, Proposed lays proposals over that.
7. **Open from where the thing is.** A row in the view picker, and a button on the card of every node it can edit
   (vessels: "Edit the <Vessel>'s ability matrix"). It opens as the page itself (not a frame), because the database is
   served only to the full page, signed in.
8. **Be written by the build.** `froglet_atlas build --html` writes it beside `index.html` (see `write_html` in
   `Tools/Build/froglet_atlas/__main__.py`), and `/loop-atlas` section 6 publishes it.

Until the atlas has a workbench registry, steps 7 and 8 are edits to `page/froglet.template.html` (the tab in
`buildTabs`, the card button) and to `write_html`. Say so in the PR so parallel atlas work does not collide there.

Name the page and its buttons with the glossary's words: "<Thing> workbench", Propose, Plan, Enact, Copy the
prompts, "the atlas database" for the store.

## Add a tool or skill

The Tools view lists every skill (`.claude/skills/*/SKILL.md`), build tool (`Tools/Build/*`), CI workflow and
artifact, with what each touches, read from the files themselves, sorted by **subject** (Vessels, Ecology, Games and
modes, UI, AI, the atlas, ...: `Tools/Build/froglet_atlas/subjects.py`), so one circle holds everything the studio has
for that part of the game. A tool's subject comes from its name first, then its description's opening. So:

- A build tool: give the script a module docstring whose first sentence says what it does; the Tools view shows it.
  Name it `<verb>_<subject>_...` (`author_`, `check_`, `audit_`, `render_`, `measure_`, `fix_`): the verb becomes its
  "Does" fact. If it lands in the wrong subject, add a word to that subject in `subjects.py`.
- A skill: a `description` that says when to use it. If the skill works on the atlas, use the glossary's words and add
  its `SKILL.md` to `LINT_GLOBS` in `Tools/Build/froglet_atlas/glossary.py`.
- To make a tool reachable from the things it works on (a vessel, a loop), add a relation from those nodes to its
  `tool:` or `skill:` id in the view generator that owns them.
- Usage: two cards open the Tools root: "Most used" (the top ten skills and build tools) and "Skills by how often
  they are used" (a box per rhythm: used every day, every week, this month, in the last 3 months, no use recorded).
  Every skill and tool card says how often it is used, and the lens "Uses (PRs naming it)" sizes them. The counts come
  from the committed snapshot `views-in/skills/usage.json`; refresh it with
  `python3 Tools/Build/froglet_atlas/fetch_skill_usage.py` (needs `gh`; it fetches about 1,500 PR descriptions and
  4,000 commits of history without file contents). Nothing logs a skill being run, so a use is a PR or commit that
  names `/<skill>`, a path in its folder or one of its scripts (`gates.sh` for `/ship`).
- History: the People and Time views and every "Worked on" / "Who worked on it" list read the git history. A clone
  without it (shallow, CI, the froglet.games port) builds them from the committed snapshot `views-in/history/`;
  refresh it on a full clone with `python3 Tools/Build/froglet_atlas fetch-history` (needs `gh`; about 7 minutes the
  first time, then only the PRs that changed). A `pr:<n>` some view links that the history does not hold yet gets a
  small card under People > Newer pull requests, so its link always opens.

## Add a depiction

Every kind of node can show pictures that change with zoom depth (`VIEWS.md` section 5.10). Start from the gap list:
`python3 Tools/Build/froglet_atlas visuals`. For a kind it names, decide which picture says something at a glance, at
name size, at card size and up close, and take each from where the game keeps it (the asset's own Sprite field, the
HUD, the config the game reads), never a hand-picked stand-in. Add an entry to `model/depictions.yaml`: a path
`pattern` source needs no code; anything else gets a resolver in `Tools/Build/froglet_atlas/depict.py`. Mark a layer
`distinct: true` when many records might share one placeholder picture. Rebuild with `--html`, then look at the node
zoomed out and in: the name must stay readable and the children must stay visible.

## Add a term

When you need a word the glossary does not have, add it to `Docs/LoopAtlas/glossary.yaml` (`id`, `term`, `group`,
`is`; `code` for where it lives; `aka` for older words; `avoid` only for a wrong phrase someone actually used, as
`[phrase, say instead]`), then `python3 Tools/Build/froglet_atlas terms --write` and commit `GLOSSARY.md` with it.
Reuse a word before minting one. The Terms view shows the glossary on the atlas itself.

## Colour: wear the colour set, never pick a hex

Every atlas page wears one of the game's colour sets (Photic, Nocturne, Dart Frog, the colour-vision sets, ...), in
Deep Sea or Shore, from the scheme picker in its bar; the choice is kept in this browser and every page follows it.
The tokens come from one generated block, `page/schemes.html`, that each page carries between `<!--atlas-schemes-->`
and `<!--/atlas-schemes-->` (`Tools/Build/froglet_atlas/schemes.py`; `froglet_atlas check` fails when a page's copy
differs). In a page, colour with a token: `var(--ink)`, `var(--soft)`, `var(--cta)` with `var(--on-cta)` text on it,
the families `var(--c-jade)` ... `var(--c-grey)`, the meanings `var(--now)` `var(--plan)` `var(--prop)` (layers) and
`var(--good)` `var(--warn)` `var(--bad)` `var(--info)` `var(--idle)` (status), and `var(--ramp-0)` ... `var(--ramp-6)`
for a measure. A canvas reads them with `ATLAS_SCHEMES.token(name)` and repaints on the `atlas-scheme` event. A
generator may still give a kind or a status a hex in its manifest: the page snaps it to the nearest family of the worn
set, and gives each kind of a view a different family. When the game's colour sets change,
`python3 Tools/Build/froglet_atlas schemes --write` regenerates the block and syncs every page.
