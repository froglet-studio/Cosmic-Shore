# The Froglet Atlas: every view of the studio, one zoom

Garrett, 2026-12-05: "We have a loop atlas now, but I want to be able to slice through the project from more
perspectives than gameplay loops ... a contributor atlas that can show who did what ... a time atlas that can show how
much effort has been put into each aspect ... consider all the different ways that we could navigate the project using
the semantic zooming fractal approach ... access anything and everything Froglet Games in one interface that can
switch between many different views ... powerful and expressive enough that we can develop from this tool."

The Loop Atlas map (https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw) becomes the **Froglet Atlas**: one page, many
**views**, one navigation. Each view is a tree you zoom into (the Code Atlas's semantic zoom, `CODE.md`); every node
has a canonical id, so the same thing appears in many views and you can jump from one view to the same node in
another. **Lenses** colour and size any view by a number someone measured (effort, commits, owners, events fired,
open risks), so "who did what" and "how much time went where" can be asked of loops, code, vessels or docs alike.

This file is the **contract** every view generator keeps, including the ones other sessions write (contributors and
time from git; Notion and instrumentation). `views.schema.json` beside it is the machine form; `froglet_atlas
check` enforces it. The words used here (view, node, container, card, relation box, group, lens, layer, workbench)
are defined in `GLOSSARY.md`; the step-by-step guide for adding a view, lens, workbench or activity source is
`CONTRIBUTING.md`.

## 1. The pieces

| Piece | What it is | Where |
| --- | --- | --- |
| **Record** | One node: a thing in the studio (a loop, a file, a vessel, a person, a doc, a decision, an event, a week). | inside a view |
| **View** | A tree of records under one root, plus how to draw it (kinds, colours, default lens). | `views-out/<view>/view.json` (+ `records.json` or shards) |
| **Generator** | Python that builds one view from the repo (or from a committed snapshot). | `Tools/Build/froglet_atlas/views/<view>.py` |
| **Snapshot** | Data that cannot be read from the repo at build time (Notion, analytics exports), committed as JSON. | `Docs/LoopAtlas/views-in/<source>/` |
| **Lens** | Numbers (or per-person numbers) keyed by canonical id, rolled up any tree. | `views-out/lenses/<lens>.json` |
| **Index** | Every view, every lens, and `xref` (id -> the views that hold it), written by the build. | `views-out/atlas.json` |

`python3 Tools/Build/froglet_atlas build` runs every generator, validates, and writes `Docs/LoopAtlas/views-out/`
(ignored by git, like `code-out/`). `build --html DIR` also writes the page (`page/froglet.template.html`) and
everything it loads, ready to publish. `check` validates without writing. `list` prints the views and lenses.

**Publishing: the claude.ai map is the guest build (2026-12-11).** Invited guests from outside the studio can open the
claude.ai map, so it is always built with `build --html DIR --guest` (`froglet_atlas/guest.py`): no For you view (no
`fy:` record, shelf entry, `xref` entry, Find row or tour step), no `views/access.json` (the roster with Claude user
ids; the page falls back to its default role), and none of the Team view's approval queues (`approval:`) or hand-offs
(`handoff:`), with every link, lens value and `queue` count that named them. The map then lands on its usual start
view, and the tour shows its `unless: foryou` step instead (`model/tour.yaml`). The build fails if any of that is left
in the folder. The froglet.games site (`build --web DIR`, `web/PORT.md`, behind the roster-only Worker) is always the
full build; `--guest --web` is refused.

## 2. Canonical ids

An id says what a thing **is**, not where it sits, so two views that show the same thing use the same id. The prefix
is the kind of thing. Ids are case-sensitive, never reused, and contain no whitespace at either end.

| Prefix | Thing | Example | Owner (who mints them) |
| --- | --- | --- | --- |
| `L:` | a loop of the Loop Atlas (`L:<loop id>`), a vessel (`L:vessel/<V>`), a verb (`L:verb/<V>/<Element>`) | `L:arc.activation`, `L:vessel/Squirrel` | loops view / Code Atlas |
| `d:` `f:` `t:` `m:` `n:` `o:` `v:` `s:` `img:` | Code Atlas nodes: folder, file, type, member, namespace, Unity object, serialized value, doc section, picture | `f:Docs/ACTIVATION.md`, `t:CosmicShore.Game.VesselStatus` | code view (`code_atlas.py`) |
| `V:` | a vessel class | `V:Squirrel` (equivalent to `L:vessel/Squirrel`) | fleet view |
| `A:` | a vessel's ability for one element | `A:Squirrel/Time` (equivalent to `L:verb/Squirrel/Time`) | fleet view |
| `E:` | an element | `E:Time`, `E:Charge`, `E:Mass`, `E:Space`, `E:Omni` | fleet view |
| `G:` | a game card (arcade, arena, party) by its asset name without `ArcadeGame` | `G:Regatta` | games view |
| `GM:` | a `GameModes` enum member | `GM:Regatta` | games view |
| `pilot:` | a pilot callsign | `pilot:Sight` | fleet view |
| `P:` | a person (the name in `Docs/TEAM.json`, or the git author name when not there) | `P:Garrett` | people view (contributors thread) |
| `lane:` | a swim lane (`lanes.json` key, vessel or game name lowercased) | `lane:ecology`, `lane:squirrel` | team view |
| `area:` | an owned area in `Docs/TEAM.json` `owners` (slug of its name) | `area:activation-onboarding-ftue-the-first-run-flow` | team view |
| `skill:` | a Claude skill in `.claude/skills/` | `skill:loop-atlas` | tools view |
| `tool:` | a build tool, `Tools/Build/<name>` without extension | `tool:loop_atlas` | tools view |
| `wf:` | a CI workflow file name | `wf:loop-atlas-check.yml` | tools view |
| `asm:` | an assembly definition | `asm:CosmicShore.Game` | systems view |
| `sys:` | an architecture system (a `Docs/claude/` topic or a key system) | `sys:soap` | systems view |
| `rule:` | a LOCKED rule or a decision with its date | `rule:pvp-is-petals-only` | decisions view |
| `dec:` | a recorded decision or ledger move | `dec:ledger/2026-11-20T…` | decisions view |
| `stage:` `blocker:` | a launch stage, a launch blocker | `stage:beta-1` | launch view |
| `risk:` | a risk or open problem (trunk incident, verification gap, drift) | `risk:verify/<slug>` | risks view |
| `persona:` | a player persona (`personas/journeys.yaml` id) | `persona:lena` | players view |
| `ev:` | an analytics event name | `ev:combo_completed` | instrumentation thread (the loops' `measure.event` too) |
| `metric:` | a measured KPI or dashboard number | `metric:d1_retention` | instrumentation thread |
| `web:` | a source of froglet.games visits in its channel (`web:<channel slug>/<source>`, Froglet Analytics `/v1/traffic?game=website`) | `web:organic-social/linkedin` | data view (Website traffic) |
| `notion:` | a Notion page or database row (`notion:<uuid without dashes>`) | `notion:1f2e…` | Notion thread |
| `drive:` | a Google Drive shared drive, folder or file (`drive:<Drive id>`; `drive:mydrive` and `drive:shared` for Garrett's My Drive and shared-with-him files) | `drive:0ABGbt4CZxSY3Uk9PVA` | drive view (`views-in/drive/`) |
| `case:` | a cross-platform case study (`case:<file stem>`) and its events (`case:<study>/<nn>`) | `case:manta-remake` | case studies view |
| `figma:` | a Figma design file or FigJam board by its file key; `figma:<key>/<page id>` for a page | `figma:fjZtY2LkKpbVEku4H4dyum` | Figma thread |
| `flow:` | a flow chart (`flow:<slug>`, file `flows/<slug>.yaml`), a shape or section on it (`flow:<slug>/<node id>`: the FigJam node id for imported boards, `n…` for shapes drawn on the atlas), a roadmap stage (`flow:<slug>/stage/<id>`) | `flow:how-players-get-do-learn/129:1371` | planning view (`FLOWS.md`) |
| `concept:` | an idea the flow charts carry, joined to loops and drivers with the game's standing on it (`flows/concepts.yaml` id) | `concept:xp-track` | planning view |
| `day:` `week:` `month:` | a span of time (`week:2026-W48`, ISO dates) | `month:2026-11` | time view (time thread) |
| `commit:` `pr:` | a commit (short sha) or a pull request number | `pr:2272` | people / time views |
| `lore:` | a lore entry in `Docs/Lore/*.yaml` (`lore:<id>`), a domain (`lore:domain/<Ruby|Gold|Jade>`), a pilot's story (`lore:pilot/<CALLSIGN>`, `x` = its `pilot:`) | `lore:hypersea`, `lore:pilot/ENSIGN` | lore view (`lore.py`) |
| `artifact:` | a claude.ai artifact by its link id: the library's (`Docs/Artifacts/artifacts.json`) or one linked from a doc, named by the bold title or link text before the link | `artifact:25CvRSxBrjcxEUngEiCzEn` | tools view (`tools.py`) |
| `I:` | an idea: an item of `model/items.yaml` (`I:<item id>`), a proposal (`I:P<n>`), a loop's proposed change or a new loop (`I:loop/<loop id>`) | `I:kit-drift`, `I:P6` | ideas view |
| `lab:` | a lab: a prototype rig in a browser page, editor window or headless model (`Docs/LoopAtlas/labs/labs.yaml` id) | `lab:angler-command-lab` | labs view (`labs.py`) |
| `job:` `exp:` | an experiment: a Froglet Compute job (`Docs/Compute/jobs/<id>.json`), a sim, sweep, harness or lab rig in `Tools/Build` (by file or folder name) | `job:drive-rhino-regatta`, `exp:loop_timescale_sim` | ideas view |
| `qa:` `playtest:` `build:` `test:` `ci:` `scene:` | a QA backlog item (`qa:QA-…`), a submitted test session (`playtest:<results file>`), the build it ran on (`build:<sha>`), an edit-mode suite (`test:<Suite>`), a workflow's last run (`ci:<file>`, `x` = its `wf:`), an Amoebius test scene (`scene:<Mode>/I<n>`, one card at one intensity) | `qa:QA-EDITMODE-TESTS`, `test:RearViewLawTests`, `scene:SkimRace/I2` | tests view |
| `metric:atlas/` | one of the atlas's own measures (Studio view) | `metric:atlas/prs-naming` | studio view |
| `asset:` | a Unity asset by repo path: material, shader, model, prefab (`x` names its `f:` file) | `asset:Assets/_Models/ShieldShader_Mat.mat` | assets view |
| `tumult:` | Tumult, the web tabletop game (froglet-studio/TumultTTG): the link's steps (`tumult:link/<step>`), its loops (`tumult:L:<id>`), bloodlines (`tumult:sp/`), trait cards (`tumult:card/`), the paintings both games show (`tumult:art/<KEY>`, `x` = its `lore:pilot/`), places, foes, missions, server modules, docs | `tumult:link`, `tumult:L:expedition` | tumult view (`tumult.py`) |
| `kit:` | everything one vessel is made of, in the assets view (`x` = its `V:`) | `kit:Squirrel` | assets view |
| `bucket:` | a group: a container the page or a generator made to keep a crowded container readable; never cross-linked | `bucket:fleet/Time` | any view, local |
| `learn:` | a concept or fact of the Onboarding tree (`Docs/Onboarding/concepts.yaml` id) | `learn:petals`, `learn:fact-pvp` | onboarding view |
| `pm:` `jog:` `call:` | a task of the team's project management (`pm:JOG-<Notion ID>` imported, `pm:T-<id>` added on the Tasks page), a jog (sprint), a team call whose notes were triaged (`call:<date>`) | `pm:JOG-1415`, `call:2026-12-02` | tasks view (`views-in/tasks/`, `TASKS.md`) |
| `term:` | a word of the atlas's glossary (`glossary.yaml`) or of the loop ladder (`term:tiers/<n>`, `term:drivers/<id>`) | `term:workbench` | terms view |
| `law:` `finding:` `canon:` | a law of the canon (`Docs/Canon/laws.yaml`), a finding (where the game departs from one), and the Canon view's own records (`canon:check/<id>`, `canon:grammar/<Vessel>/<Element>`, `canon:faction/<type>`) | `law:element-grammar`, `finding:two-arks` | canon view |
| `insight:` | an insight: a finding computed by crossing views (`insight:<detector>/<slug>`), regenerated on every build | `insight:docs/docs-team-md`, `insight:blind/l-round-time` | insights view (`insights.py`) |
| `fy:` | the For you view's own cards: a person's day (`fy:person/<Name>`, `x` = its `P:`), what changed since yesterday (`fy:changed`, `fy:changed/<kind>`, `fy:changed/<lane>`) | `fy:person/Garrett` | for you view (`foryou.py`) |

A generator that needs a new kind of thing adds a prefix here in the same PR. A view may hold ids it does not own
(the fleet view places `f:` files under a vessel); it then writes only `p`/`c` for them, never their card, and the page
takes the card from the owning view (§5).

## 3. A record

A record is the Code Atlas record (`CODE.md`, "The data model") with a few more fields. Every field is optional
except `k` and `n`. Short keys keep big views small; generators write them through `View.add()`.

| Key | Type | Meaning |
| --- | --- | --- |
| `k` | string | kind (a key of the view's `kinds`, e.g. `vessel`, `person`, `doc`, `week`) |
| `n` | string | the name the page shows |
| `p` | id | parent **in this view** (the root has none) |
| `c` | [id] | ordered children **in this view**; each must be a record of this view |
| `r` | {rel: [id]} | relations to any id in **any** view, by relation name (§4). The page shows each as a box of equivalent nodes |
| `x` | [id] | other ids for the **same** thing (`V:Squirrel` <-> `L:vessel/Squirrel`); the page merges their cards and lenses |
| `d` | string | what it is or does, in plain words (a card's first lines; markdown-lite: `**bold**`, `` `code` ``) |
| `f` | [[label, value]] | facts, shown as `label = value` rows, most important first (the Code Atlas `f` rows also carry a 3rd item: a referenced id) |
| `m` | {name: number} | measures on this node (lines, commits, hours, events, players); any `m` key can be used as a lens without a lens file |
| `ly` | `now`/`plan`/`prop`/`x` | the layer it lives on (Loop Atlas meaning; `x` = Proposed only). Absent = Current |
| `st` | string | a status word (`built`, `part`, `dark`, `open`, `done`, `blocked`, `red`, `green`, ...) coloured by the view's `status` table |
| `who` | [id] | the people (`P:`) responsible, newest or most first |
| `t` | [start, end] | ISO dates (`YYYY-MM-DD` or full timestamps) the node spans; a point in time is `[at, at]` |
| `tg` | [string] | tags, for the find box and filters |
| `w` | number | layout weight (default: the square root of its descendant count, at least 1) |
| `path` | string | a repo path (opened as the Code Atlas node `f:`/`d:` of that path) |
| `url` | string | an outside link (Notion, GitHub, a dashboard, an artifact); shown as a link on the card |
| `run` | string | a page beside the atlas that runs here (`labs/<id>.html`, the Labs view): the card shows **Run it here** (in the overlay) and **Open as a full page** |
| `im` | [int] | picture indexes into the Code Atlas thumbnail sheets |
| `src` | string | where the record's facts came from (a repo path with `#section`, or `snapshot:<file>`) |
| `hl` | string | a container's headline: one short line of what it holds (counts, state, who), drawn under its name while its things are too small to read, in place of the list of its biggest ones |
| `body` | string | long text (a decision's words, a doc section, a Notion page's opening); shown as the "Read" leaf |
| `img` | string | a picture of the thing itself, beside the page (`icons/<path under Assets/>`, or `previews/<slug>.png` from `Tools/Build/asset_previews.py`; the build copies it): drawn in the node and on the card |
| `mesh` | string | a model's 3D mesh beside the page (`meshes/<slug>.json`: `{b: [lo, hi], v: [x, y, z quantised 0..1023, ...], t: [i, j, k, ...]}`, at most ~6,000 triangles): the card shows it in a viewer you turn, zoom and see as wireframe |
| `vs` | {source: path \| [path] \| [element]} | a depiction's resolved pictures (§5.10), written by the build from `model/depictions.yaml`, never by a generator; `el` = the element that tints its petals |
| `tx` | string | a material's texture as a small PNG (`previews/<slug>-tex.png`), shown beside its preview |
| `form` | string | how its children are laid out (§5.1): `pack` (default), `orbit`, `web`, `tree`, `ladder` (rows by `quiz.row`, the bottom row first, never split into groups: the Onboarding view) |
| `rn` | {rel: [string]} | one short note per item of `r[rel]`, in the same order: why a doc is about it (`l` linked by hand, `t:<term>` names it in the title, `h:<term>` in a heading, `c:<term>` governs its code, `m:<term>:<n>` mentions it n times, `v:<name>` a task's doc reached through what it is about) or an amount (`12 h`). Written by the build's shared passes (§4.1), never by a generator; the card shows it beside the item
| `quiz` | object | Onboarding view only: a concept's description parts (`does`, `use`), examples (`ex`), question generators (`gen`) and `row`; on the view's root, the `tables` the generators draw from (`Docs/Onboarding/README.md`) |
| `loop` | object | Loops view only: the classic loop map's shape. `ph` the steps of one pass (names; `pd` their notes), `at` the step of its parent it happens in, `core` the loop its parent is built round, `reps` passes per step of the parent, `tier` + `term`, `dv` its drivers; on the view's root, `tiers` and `drivers` for the clock strip and panes. The page draws a record with `ph` as a ring with its steps on the rim (§5) |

## 4. Relations

`r` names a relation; the page shows a box per relation, labelled by the view's `rels` table or by the names below.
Generators write both ends when both are theirs; the build writes the reverse end of every relation into the target's
view when that view knows the reverse name (`views.schema.json` `$defs.reverse`). Common names:

| Relation | Reverse | Meaning |
| --- | --- | --- |
| `code` | `loops` | the code that implements a thing (Code Atlas meaning). Only code that names a loop lands in the loop's `code`: any other record's `loops` lands under `@<its view>` ("In Players"), or the name its view sets (`View.loops_back`: games `games`, decisions `decidedBy`; players none) |
| `docs` | `about` | documents about it |
| `owner` | `owns` | the person or area that owns it |
| `by` | `did` | the people who made it (commits, sign-offs, decisions) |
| `in` | `holds` | the place, game or group it belongs to (when it is not its tree parent) |
| `uses` | `usedBy` | depends on |
| `feeds` | `fedBy` | sends players or value to |
| `measures` | `measuredBy` | an event or metric that counts it |
| `decides` | `decidedBy` | a rule or decision that settles it |
| `risks` | `riskTo` | an open problem it carries |
| `when` | `during` | the time spans it happened in |
| `needs` | `neededBy` | a prerequisite: what must be understood first (Onboarding view; drawn as an arrow down to it) |
| `labFor` | `labs` | a lab and the vessels, elements, games, systems, lore and skills it decides something about (on their cards: "Labs") |
| `worksOn` | `work` | a task of the team's project management and the vessels, modes and loops it is about (tasks view; on a vessel's card: its open and finished tasks) |
| `same` | `same` | weaker than `x`: closely matching things in another source (a Notion page about a loop) |
| `governs` | `governedBy` | a law of the canon that applies to it (the card shows it under "Canon") |
| `abstracts` | `abstractedBy` | the ledger rules a law generalises |
| `cites` | `citedBy` | a dated source, in any medium, that a law or finding rests on |
| `breaks` | `brokenBy` | the law a finding departs from |
| `near` | (none) | closest across sources: written by the build (Adamic-Adar over every relation, hubs skipped), at most 3 cards in other views |
| `flags` | `insights` | an insight and the nodes it is about (a card lists its insights under "Insights") |
| `visits` | `visitedBy` | a persona's journey step and the loop it passes through (Players view; "Journeys through it" on the loop) |
| `read` | `shapes` | "Read about it": the doc sections and docs about a record, best first, at most 8 (two per doc), each with its reason in `rn` (§4.1). On a doc or section, `shapes` ("This doc shapes"): what it names in its title or headings, the code it governs, and what links to it by hand, game parts first |
| `builtGames` `builtVessels` `builtOther` | `builtBy` | on a person: the games (`G:`), vessels and abilities (`V:` `A:`) and loops, systems, lore, skills, tools and experiments they changed, by attended + agent hours, with the hours in `rn`; on the thing: "Who worked on it" (§4.1) |

### 4.1 Passes over every view

After every view is built and linked, the build runs passes that read all views at once, so every view gains them
without a line in its generator:

- `depict.apply` (§5.10) and `near` (above).
- **Read about it** (`Tools/Build/froglet_atlas/readabout.py`): every record (not buckets, the Docs and Time views'
  own records, commits, days, PRs) gets `read`: the Docs view's sections (`s:`) and docs (`f:`) that name its id, name,
  `x` twins, code-name tags, code files, types and folders (`code`, `path`) or asset paths. A title outranks a heading;
  passing mentions count only for words in at most 2% of sections (a code name such as `AudioSystem` counts from one
  mention); hand links (`docs`, `about`, `cites`, a `path` to a `.md`) come first. Docs get `shapes`, the reverse
  without passing mentions. Only ids go in `r`; the Docs view holds the text.
- **Worked on** (`Tools/Build/froglet_atlas/workedon.py`): the People view's `effort-hours` lens (hours per file, split
  by person) mapped to things: a file a record names; a file whose path names a game mode (`MinigamePerchRun.unity`)
  or a vessel (`SquirrelBoost.cs`); a file in a vessel's `kit:`; else a folder a record names. Writes `builtGames`,
  `builtVessels`, `builtOther` on each person and `builtBy` on each thing. Needs the history: `history-out/`, a full
  clone, or the committed snapshot `views-in/history/` (`froglet_atlas fetch-history`), which a shallow clone uses.
- **Insights** (`Tools/Build/froglet_atlas/insights.py`, after `near`): detectors cross every view and write the
  Insights view (§9); every record an insight `flags` gets `insights` back, and the lenses `insights` and
  `insight-severity` count them.
- **For you** (`Tools/Build/froglet_atlas/foryou.py`, after Worked on): reads the Team, Tasks, Insights and People views (after
  Worked on) and the history snapshot, and writes the For you view (§9): per person, what waits for them and what
  changed since yesterday, each item the real node in the view that owns it. Adds nothing new to the map.
- **Card order** (`Tools/Build/froglet_atlas/cards.py`, after For you, last): orders every record's `r` so a card reads best first:
  what a person built; what the thing is about (an insight's `flags`, a lab's `labFor`, a doc's `shapes`, a task's
  `worksOn`, its `owner`, a Notion, Drive or Figma page's `same`); then Who worked on it, Read about it, Tested by, Labs, Insights,
  Tasks; then the view's own relations in the generator's order; last the weak or huge ones (`same` as a weak match,
  `near`, `did`, `worked`, `prs`, `when`). Task lists (`work`, `owns`) go open first, newest first; `same` and
  `near` drop what another box of the card already shows. A Tested by box of two or more gets a one-line summary as
  its first line (the fact `Tested by`: "30 checks: 16 compute searches, 13 sims, 1 scene; no scene flown yet", a scene
  counting as flown once it has a sign-off). Read about it ranks ties by mention count and gives a task
  the docs of the things it is about. The card shows 10 chips per box (best first, "Show all" for the rest), splits a
  long box holding several kinds into one row per kind, never repeats a doc another box shows, and drops a fact row
  that a box with the same name already shows.

## 5. How the page puts it together

- **First-run tour**: a newcomer's first visit spotlights six controls in turn (For you, zoom, the card, Find, the
  layer menu, Insights), one sentence each, from `model/tour.yaml` (checked by `froglet_atlas/tour.py`, in
  `atlas.json` as `tour`). It shows once per browser after the landing renders; a link to one card only offers it in a
  toast, and anything the person does first puts it off to the next visit. Esc skips; the `?` button (or the ? key)
  opens it again with every keyboard shortcut. Edit the words in the YAML, never in the page.
- **Choosing a view**: the top bar names the view you are in, under its shelf, and the views you used last. Click
  the name or press V for the view picker: every view on one of five shelves by the question it answers
  (`model/shelves.yaml`, in `atlas.json` as `shelves`), the atlas's other pages beside them, a description of the
  one under the cursor, and a dot on each view that also holds what you have selected. Typing narrows it by name
  (by description when no name matches); arrows move, Enter opens. Find also lists a view whose name matches.
- **Switching views** keeps you on the same thing when it can: the node you are on, or the nearest node above it,
  is looked up in `xref` (and through `x`); if the new view holds it, the camera flies to it there.
- **"Also in"**: every card lists the other views holding the node, one tap each.
- **Relations are zoomable**, as in the Code Atlas: a relation box holds the related nodes themselves. A related id
  that belongs to another view is drawn with that view's record (loaded on demand), so a vessel's Code box in the
  fleet view zooms straight into the code, and a person's Did box zooms into the loops they built.
- **Lenses**: the lens picker colours every circle by a lens value, rolled up over the tree (`sum` of children when the
  node has none of its own), and optionally sizes circles by it. A lens keyed by `f:`/`d:` paths also reaches every
  node with a `path` or a `code` relation, so an effort lens made from git reaches loops, vessels and docs.
- **Layers**: Current / Planned / Proposed filters dim records whose `ly` is not on the chosen layer.
- **Time**: the When slider fades every record whose `t` starts after the chosen day (§5.7).
- **Find**: one box over every view's names, tags and ids, from a small index the build writes (`views/find.json.txt`,
  `froglet_atlas/findindex.py`: names, other names, ids, kind, home view, one picture; never bodies), fetched when the box
  is first focused. One thing in many views (same id, an `x` twin of the same name, or a same-named vessel, game, person,
  skill..., or a game and the loop or combo loop of the same name) is one result that says "also in" its other views. Ranked exact name, then prefix, a word, other names, ids,
  the one-line text of laws, terms and insights, then near spellings; the game's own things before passing mentions.
  Results come grouped by view with counts ("All N in Docs" narrows to one view); arrows, Enter, Esc; `/` or Ctrl+K focuses it.
  `in:<view>` keeps what lives in a view (`in:docs audio`) and `kind:<kind>` what is of a kind (`kind:game rush`);
  typing either offers the view or kind names to complete.

### 5.1 The visual key (shape, fill, halo, edges, form)

Every view is drawn in one grammar, and the page's key is generated from the view's `kinds`, `status` and `rels`:

- **Shape = kind.** A kind's `shape` in `kinds` wins; otherwise its name picks one: `circle` a thing, `hex` an asset
  (prefab, material, model, shader, scene), `page` (folded corner) writing, lore or a doc, `diamond` a decision or rule,
  `spark` an idea or proposal, `test` (square with a check) a test, `tool` (rounded square) a tool, skill or
  workbench, `pill` a person, `risk` (red triangle) a risk, `question` (hollow, dashed, "?") an open question or hole.
- **Fill = layer** (`ly`): solid is Current, tinted with a firm rim is Planned, dashed outline with no fill is Proposed.
- **Halo = status** (`st`), coloured by the view's `status` table.
- **Risks** in a record's `risks` relation are pinned to its rim as a red triangle with a count; they take no slot.
- **Edges** are drawn only between siblings you can see: `feeds` cyan with an arrow, `combos`/`flies` a gradient of
  the two element colours, `uses`/`refs` thin grey dotted, `decides` gold, `measures` jade dotted, `riskTo` red,
  `train`/`cross` cyan/violet. An edge touching a Proposed record is dashed. Links that leave the circle end in a rim
  stub with a count.
- **Crowded containers summarise themselves.** More than 26 children are put in **groups** named by what they share,
  tried in this order: their kind, status, layer or file type (when these split them); else the one facet that covers
  them best with even groups (scored by coverage and balance): the flow chains they form through `feeds` (named "From
  'first step'"), their sub-folder, a fact they share (`Shader: X`), what they relate to (a concept, a doc, a vessel),
  the studio subject their name or description names (Vessels, Ecology, Games and modes, UI ...: the table in
  `Tools/Build/froglet_atlas/subjects.py`, written to `atlas.json` as `subjects`), who made them, a tag, a word their
  names share; else runs of dates. When nothing groups them they become an
  **index** (form `index`): every one in one grid, its name written under it, biggest first or by name. Never letter
  ranges, never a chain of "the other N" circles. A generator that knows a better grouping (a subject, a game, a
  vessel) makes its own groups (`bucket:` ids) and the page keeps them. While a circle's things are too small to read,
  a line under its name names its biggest ones; its card's **Inside** lists its groups as bars (tap one to fly there)
  and how its things split by kind, status and layer.
  A container of 4 to 26 **dated** things with no form of its own (case study events, a board's months) becomes a
  **timeline** (form `timeline`): its things in date order along one axis, month or year marks under it.
  A generator that gives its things an order (the current jog first, then the next) sets form **`rows`**: they are laid
  out in that order, left to right and top to bottom, sized by weight, never shuffled by packing.
  A plain container (form `pack` or `rows`, not in the Loops view) **opens only once it is 40 px across**: smaller, it
  is one named circle with how many things wait inside (or its headline `hl`), never a blob of unreadable dots. A
  group of one is never made: the thing stands by itself.
  An **open** container is always drawn as a circle, so what it holds stays inside its outline; its own shape (a page,
  a tool, a person) rides as a small badge on its upper-left rim. Closed, it keeps its shape.
  Things named by month or week ("Oct 2026", "2026-10", "Week 3") are laid out in calendar order (form `rows`); a
  container with no headline of its own whose things carry a status says how they split ("26: 14 High, 6 Medium").
- **Form** (a record's `form`, or its kind's `form`, else by kind): `orbit` puts the children that are steps (loops,
  places, verbs, abilities) on a ring with the flow drawn round it, and packs the rest in the middle. Loops, hubs,
  places and vessels are orbits by default. A vessel's orbit draws each combo (its `Chain` fact, `Element: step → ...`)
  as edges from verb to verb in the element colours; selecting the combo lights its chain.

### 5.2 Workbenches and the card's action bar

Every card has an action bar (Read, Edit, Propose, Test, Ask, Measure) and the workbenches that match it, both from
`model/workbenches.yaml` (written to `views/workbenches.json` by the build, checked by `froglet_atlas check`). A
workbench either opens a page (the vessel and game workbenches in `vessels.html`) or is a form on the card that writes
one `requests` row with step `idea` and an `items.yaml` area, which the daily steward turns into a Proposed item. Each
form also copies a prompt, so the work can start in a Claude session at once. The form's proposals are listed on the card it was sent from (`on`) and are staged like a vessel rework: sent,
Proposed on the atlas once the steward applied it, then Planned and Enacted by an editor (decisions rows on the item
id; anyone can ask). Enact copies the prompt, which names the skills for that kind of asset from the file's `skills`
table (/asset-surgery for any Unity file, /ability-icon for icons, /vessel-model for models, ...). Add a workbench by
adding an entry.

**Ask** opens a question box on the card with three suggested questions for its kind (vessel, ability, game, loop, doc,
person, insight, task, law, anything else). The viewer's own Claude (the page's `sample` capability, declared when the
map is published; one request per press) answers in at most about 120 words from the card alone: its facts, its
relations by name and kind (about 70 at most), the excerpts of its first six Read about it docs (the Docs view's section
text, near 400 characters each) and its first five Insights, with nothing else fetched. One hop: when the question names a
node the card relates to (a relation, a node it holds or the one holding it; matched on names, near spellings count),
that node's description, facts, first relations and first Read about it excerpt follow the card, and the answer says
"Also read" with its chip. The prompt stays under about 8 KB (fewer relations first). Claude cites `[[id]]`; the page
shows each as a chip and drops an id the card did not hold. **Turn into idea** opens Spark filled with the question
and answer (a `requests` row only). Where sampling does not exist (the froglet.games port, a runtime without it) the
box still shows the questions and **Copy as prompt**.

The vessel workbench shows the icon the HUD and the Hangar show for each element (`Tools/Build/hud_icons.py` reads the
HUD prefab's ability row) and the Hangar's and the Fleet Codex's name beside its own, and lists every disagreement
(a different name, no Codex entry, a LOCKED slot, a borrowed or non-icon sprite, placeholder art).

### 5.3 Seeing the asset itself

Detail rises as you zoom in (Garrett, 2026-12-09: "once a single model is opened it should no longer be a low poly
representation"). A model's circle shows a still; its card opens a WebGL viewer that shows the thinned mesh at once,
then loads every triangle. The viewer draws the model with its materials (as imported, from the FBX's material remap,
or as each prefab that shows it gives them) and any slot can try any material; Clay and Wireframe modes, drag to turn,
wheel or pinch to zoom, double-click or Reset. A material's card shows a preview (a lit sphere from the colours and texture
its own shader declares; a particle or additive material shows its texture as a sprite) and the texture beside it.
Both come from `python3 Tools/Build/asset_previews.py build` (about a minute, writes the gitignored
`previews-out/`): run it before `froglet_atlas build --html`, which bundles them beside the page as `previews.json`
and `meshes.json` (the map artifact holds at most 512 files), each fetched the first time a preview or a viewer needs it. The preview is not the shader: fresnel, scrolling and dissolve show only in
Unity. Models are read as a scene (`Tools/Build/fbx_scene.py`, node transforms applied); the full meshes ride in
`full/<n>.json` bundles and the material catalogue in `modelmats.json`, both fetched only when a viewer opens. A
browser without WebGL gets the thinned mesh. Textures ignore tiling and offset.

### 5.4 Lore

The world's canon lives as YAML in `Docs/Lore/` (Garrett, 2026-12-09: lore in the repo, not Notion): `world.yaml`
(the ideas: the HyperSea, cells, Etherion, elements, domains, factions, crews, prisms, petals, lifeforms ...),
`factions.yaml` and `places.yaml` (seeded from the pilots by `python3 Tools/Build/lore.py seed`; hand edits survive,
`--force` reseeds). Pilots are read from `Docs/Pilots/art/scenes/people.json`, the file the game ships. Every entry
names its `sources` and the things it is `shown_in` (assets, docs, scenes); `lore.py check` (CI) fails on a broken
id, a missing source, non-ASCII text, or drift from `FactionCatalog.cs` and the pilots. Canon is Current; speculation
is a Proposed item in the `lore` area of `model/items.yaml`, dashed on the map until it graduates. `lore.py questions`
finds stories that contradict canon (a pilot naming another faction's word); they sit as `?` rings on the rim of what
they question. The world bucket uses `form: web`: a force layout of its sibling links inside the circle. A pilot's
circle shows the portrait; the card shows the whole painted scene (`big`), both bundled as `portraits.json` and
`scenes.json` (`lore.py pictures`, run before `froglet_atlas build --html`). The lore workbench edits an entry,
proposes a new one, or asks a question. The HyperSea's galaxy, physics and Tumult sources (the Voyage Board, Fact Sheet, Lore Bible, Etherion
Laws and Tumult World Model artifacts) are kept as repo copies in `Docs/Lore/HyperSea/` (README: what is canon, planned
and open); lore entries cite them and name each artifact in `shown_in` (`artifact:<id>`).

### 5.5 Ideas and experiments

Every card's action bar has **Spark** (Garrett's roadmap, station 5): "what is missing here", a different take, an
experiment to run, or a question. It writes a `requests` row (step `idea`, `on` = the card's id, `from` = the idea it
branches when the card is an idea); the steward applies it to `model/items.yaml`, keeping `on` and `from`. The Ideas
view grows every idea from what sparked it: `Sparks` holds one box per origin (a loop, a card, or an area), drawn in
`form: tree` (a trunk from the bottom of the circle, each child at the end of a branch, row above row), and an idea
holds its own branches the same way, so zooming in grows the next tree. Ideas come from `model/proposals.yaml`,
loops' proposed changes and Proposed-only loops in `model.json`, and items. Graduation stays a person's call
(plan, develop). `Experiments` holds the Froglet Compute jobs and the sims, sweeps, harnesses and lab rigs in
`Tools/Build`, each under the vessel (else the game) it names, with `tests` to what it tests, `code`, and
`results` = the docs that write it up. A tested thing's card shows them under "Tested by" in every view; a card
that sparked ideas shows "Ideas sparked here".

### 5.6 Tests and the test queue

**Test** on any card queues a test of that thing (a unit test, a playtest, a verification pass, a still or a clip):
a `requests` row (step `idea`, area `qa`, `on` = the card), applied by the steward like any idea; Copy prompt starts
it now. The Tests view draws the queue in `form: track` (a spiral from the centre, next up first): those requests,
then the QA backlog (`Docs/QA/QA_BACKLOG.md`) block by block, each item's halo its status (grey never tested,
yellow partial, red failed, violet blocked) and its last result from `Docs/QA/RESULTS`. Playtests sit on the build
they ran on, each verdict linked to the item it settled. Every `*Tests.cs` under an Editor folder is a suite linked
(`covers`) to the code whose types it names, grouped by game system; a suite that failed in the last QA run
(`Docs/QA/DEV_TASKS.md`) is red, fixed-awaiting-retest yellow. The lens `test-coverage` is keyed by `f:`, so it
colours every loop, vessel and folder by the suites covering its code: what is untested shows by colour. CI's last
run per workflow on bleeding-edge comes from a committed snapshot (`python3 Tools/Build/fetch_ci.py`, gh api; the
steward refreshes it) and is the halo on each `wf:` node in the Tools view and each `ci:` node here.

### 5.7 The live studio

The Studio view shows today: every open pull request under the person who opened it (`pr:<n>`, halo = CI on its
head, `code` = the files it changes) and the atlas's own measures (PRs that name an atlas id, map moves per week,
Proposed to Current time, Current loops nothing measures, game C# files no suite names, people changing the
atlas). It comes from a committed snapshot (`python3 Tools/Build/fetch_studio.py`, gh api: titles, branches,
logins, file paths, states; no bodies or diffs), refreshed before a republish. On every view the page loads it at
start: a card whose path, `code` relation or `x` meets a file an open PR changes carries gold tokens circling its
rim (one per PR, up to six) and lists the PRs under **In flight**. The **When** slider in the header is a time
scrubber over every view: dragged back, everything dated (`t`) after the chosen day fades. Live telemetry lenses
wait on the analytics key (§9, Instrumentation).

### 5.8 Together

The atlas is a shared place, not a page each person opens alone. **Presence:** everyone with the map open shows as
initials in the header, and on the card they are looking at (pink initials on its rim). The page shares only the
view, the card id and its label (artifact `room`), never a cursor or anything typed. **Comments pinned on nodes:** every
card has a Comments section; a comment is saved in the map's database (`pins`: on, view, text, by, at; read by
viewers, written by contributors) and the node shows a white bubble with the count. Names come from people's profiles.
**Owners approve graduation in their area:** an `items.yaml` area may name an `owner`. Plan, enact (develop) and drop on
an item in that area apply only when the owner or Garrett (the model's owner) chose them; the steward (`loop_atlas.py
gather`) puts anyone else's choice on its hand list with who to ask. A request can be written by any contributor, so it
is never taken as an owner's decision. Idea cards say who approves, and proposal rows say where a choice goes. Owners
set so far: AI = Yash, Tooling = Shombith; the other areas fall to Garrett until someone names an owner. **Saved
views:** the header's **★ Views** saves where you are (view, card, colour lens, layer, When), kept with your account
(`data/users/<id>/`, private) or in the browser when signed out, and copies a link to the current card.

### 5.9 The atlas as the IDE

**Unity speaks atlas ids both ways.** FrogletTools > Utilities > Froglet Atlas (`Assets/_Scripts/Editor/Atlas/`) shows
the selected asset's atlas id, with Open in atlas (the map's `#go/<id>` link, which opens whichever view holds the id)
and Copy id. A card's **Unity** button (shown when the thing is a file in the Unity project) copies
`atlas:<id> <path>`; while the window is open and following, it notices that on the clipboard and selects and pings the
asset. The id rules (`AtlasIds`, with edit-mode tests): `V:<Vessel>` = its ability map, `G:<Mode>` = its
`ArcadeGame<Mode>.asset`, `test:<Suite>` = the suite's file, `asm:<Name>` = the asmdef, any other file `f:<path>`, a
folder `d:<path>`. Unity has no web view, so the map opens in the browser.
**A keeper per container.** Every view's manifest records what it was built from (`kept`: the last commit on its
sources, its snapshot's time, the command that refreshes it). `python3 Tools/Build/atlas_keeper.py report` lists the
views whose sources changed on bleeding-edge since, or whose snapshot is older than three days; `prompt <view>` prints
the keeper's prompt (refresh, rebuild, merge the live atlas.json, republish only that view's files). The view's root
card shows the same and copies the prompt. Nothing runs on a timer: the daily steward or a person runs the stale ones.
**A planned task shows its PR, tests and measure.** Studio > Planned tasks holds every loop and item with a plan or a
build order and every proposal past Proposed (`task:<id>`, the same thing as its card). A pull request builds a task
when its branch is the task's build branch, or its title or branch names the task's id; the PR then lists the suites
that name types in its C# (`checkedBy`), and the task's card gets a section with each PR, its CI, those suites and the
task's measure (or says it has none).

### Build and test from a card (Amoebius test scenes)

Garrett, 2026-12-09: "we should be able to build and test from the atlas ... different test scenes are produced using
amoebius and links are provided for quick and convenient testing where a human can do a feel check ... sign off that
nothing breaks." Every arcade and arena card at each intensity it offers is an **Amoebius test scene**
(`Port/tools/amoebius_scenes.py`, from the cards; checks per element and mode in `Port/tools/amoebius_scenes.yaml`).
The build writes `views/scenes.json`; a game card, a vessel card (through the games it seats) and a `scene:` record show
**Test scenes**: *Fly in Amoebius* (the `amoebius://` link opens Amoebius.exe at that scene), *Copy link*, *Sign off*.
A sign-off is one `requests` row, `step: signoff`, `on: scene:<id>`, `fields: {verdict: right|off|broken, build,
missed}`; the page shows it at once, and the steward keeps it in `Docs/QA/scene_signoffs.jsonl`
(`Tools/Build/scene_signoffs.py ingest`). "Something is off" or "Broken" also queues a test request on the card's game.
The **Build** action opens the `amoebius-scenes.yml` workflow (build the game in Amoebius from a branch, render the
scenes, a pass/fail smoke verdict and stills per scene), the Android dev build prompt, or the Unity batch tests. The
Unity batch tests still run; a scene signed off in Amoebius is risk they no longer carry alone. Lens `scene-signoffs`
(keyed by `G:`) counts signed-off scenes per game.

### 5.10 Pictures at every zoom depth (depictions)

Garrett, 2026-12-11: "recognize the semantic value that the visually presentable content has at each zoom depth in each
location that it belong[s] ... generalize what we are doing there and find a process that applies it to the whole
project." The rule: **a picture earns its place at the depth where a reader can take in what it says.** At a glance a
*mark* tells kinds or elements apart (a vessel's silhouette, an element's petal); at name size the *icon* the game
itself shows (the HUD's ability icon, the arcade card's icon); at card size the *art* (the card art, the element's
flower, the L5 icon beside the base icon, the model turning); deepest the *detail* that only pays off up close (the
trail shape, the upgrade ladder, the Etherion crystal). Pictures come from where the game decided what the thing looks
like (a ScriptableObject's Sprite fields, the HUD prefab's ability row, `ElementalBarsConfig`'s petals, the model
previews), so the atlas and the game cannot disagree, and art the game is missing shows up as missing on the map too.

`Docs/LoopAtlas/model/depictions.yaml` declares it: per record kind (optionally per view), a list of **layers**, each a
**source** (`show`), a place in the node (`at`: `centre`, `rim` badge, `beside` the centre picture, a `below` row, a
`back`drop), how it is drawn (`as`: `pic`, `mark` one colour through its alpha, `petal`, `flower` = the petal five
times, 72 degrees apart, as `ElementalBarsView` lays the HUD's flower, `mesh` a turning model, `stack` live icon
parts, `row`, `petals` a chain of elements) and the on-screen radius range it holds (`from`, `to`, CSS px). For each
place the first layer that is in range and loaded wins, so a still stands in until its mesh arrives. A `centre`
picture on a container whose children are drawn moves to a **crest** on its left rim (an L5 icon sits beside it), so
it never hides what the node holds. The build (`froglet_atlas build`, `depict.py`) resolves each matching record's
sources into `vs`; the card lists them under "Pictures by zoom depth" with the depth each one takes over at.

A source is a resolver in `depict.py` (vessel class fields, HUD icons, petals, the model of a vessel's prefab, ...)
or, with no code, a path pattern in the YAML (`{pattern: "Assets/_Graphics/Icons/Artifacts/artifact_{lower}.png"}`).
`distinct: true` drops a picture more than three records of the kind share (87 game cards still point at one legacy
icon: it says nothing about any of them). `distinct: <n>` sets the limit, and the record the file is named after keeps it (seven
vessels reuse the legacy "Astrofoil Trail" card, `distinct: 1`, so only a vessel's own trail is drawn). `optional: true`
marks a layer that draws only where it matches. A **container named exactly after one vessel or one game** (its swim
lane, its test group, the ideas on it, its round loop, its docs folder) wears that thing's card art as its crest
(`named_vessel`, `named_game`), so a cluster of 92 lanes reads as 92 games at a glance with no new pictures.
`considered` in the YAML lists Sprite fields looked at and passed over, with why; `generic_words` lists names that never
earn a picture. The gap finder also lists the **art to make** (each missing L5 icon by its upgrade's name and the file
it would be, each vessel with no trail card of its own, each game on the shared legacy icon) and ability icons drawn
from the hull's folder that the HUD does not wire. Model and pilot pictures come from `previews-out` (git-ignored):
build it first (`asset_previews.py build --only models`, `lore.py pictures`), or the finder says so.

**The process for any part of the atlas** (`python3 Tools/Build/froglet_atlas visuals`, `--json`): it prints what each
layer resolved and for which records it found nothing; pictures a depiction shows from a `{LEGACY}` or placeholder
folder (art to replace); pictures too shared to be drawn; Sprite fields the game fills that no depiction reads yet; and
every kind with no depiction whose records have pictures named after them under `Assets/` (how the artifact icons,
the callsigns' scenes and the elements' Etherion stills were found). Work that list from the top: name the depth at
which each picture carries meaning, add the layer, rebuild, look at the node zoomed out and in.

The pictures (`pics/<path under Assets/>`) are shrunk when copied beside the page (at most 200 px; opaque art as
JPEG, the rest as 128-colour PNG) and ride in `pics-<n>.json` bundles of at most 80, listed in `atlas.json` as `pics`
and fetched the first time a depiction needs one. Keep bundles small: a file with hundreds of embedded pictures can't
be reviewed, and then guests from outside the organisation can't open the map.

### 5.11 The Loops view: the classic loop map, inside the atlas

Garrett, 2026-12-11: bring the good parts of the old loop atlas (`loops.html`) into the atlas, so nobody needs the
classic page. A record with `loop.ph` (VIEWS.md §3) is drawn as the classic map drew a loop: its **steps** go round its
rim, numbered and named, with an arrow from each to the next and a pulse that goes round once per pass; the faster
loops it is made of sit inside on a ring in the order of the step they happen in (`loop.at`), each joined to that
step by a thin line; the **core** loop (`loop.core`: a sitting in the long game, a role in a round, the kit in a role)
sits large in the middle; `loop.reps` rides on the circle as a pass-count badge (×4); open holes are one red diamond
on the rim with their count. Everything else such a loop holds (its code, sources, links to other views, holes, build
order) goes into one **card** in the top slot, which carries the loop's tier, name and time for one pass; zoom into the
card to read what it holds. So a loop shows loops, and no unlabelled cluster packs into it. Tap a step's name to read
what happens in it; the card panel lists the steps under **One pass**, with the loops that happen in each.

Each round holds its **role** (the kit's job in that game, `model.json` `roles`, with its own steps) and, inside it, a
**kit** slot (`loop.alias` = `L:vessel/{V}`) that the page fills with the vessel picked in the bar under the map; the
verbs that lead in that game (`loop.lead`) are bright, the rest faint. The bar under the map (Loops view only) holds
the **clock** (every tier on one log time axis, the selected loop's time for one pass lit on it), the kit vessel, a
driver filter, and three panes over the map: **Timescales** (every loop on one clock, slowest first, passes per
parent step), **Drivers** (loops per driver per tier; pick one to light its loops on the map) and **Holes** (every
open hole by tier with its proposed fill). The classic Board's work lives in the Ideas and Tasks views.

**Journeys** (2026-12-11, the classic journeys page brought in): the root's `loop.jn` holds the six personas of
`personas/journeys.json`, each layer's steps compact (`[loop index into loop.jl, day, minute, seconds, how it moved
(index into loop.jv), note, hole]`) and its fate. The bar's Journeys pane draws each persona's days as bars (red: a
hole was hit; a cross: the day they leave) for today and with the proposals; **Walk** plays one path on the map: the
map follows the player loop to loop (framing the loop's parent, so the loops around stay in view), a token names
them and the day, the loops they never reach are dimmed, and a strip gives the step's day, loop, note and hole, then
the fate. Each loop a persona reaches lists them under **Player journeys** (`journeys`) with a fact that sums their
steps. A loop's **Code** (`code`) is its Code Atlas links (`code/links.yaml` plus the repo paths it cites), so the
list opens the Code view at that file or folder.

**Faces** (2026-12-11): a loop with no loops inside (every verb and combo, and leaf loops such as The changers) is
drawn as a face, not as boxes of docs: its term (and a verb's element), its name, what it is, and, when large, its key
facts (a verb's trigger and scales; a loop's Current and Proposed). Its sources and links sit in a small card at the
top. A combo's chain goes round its rim as its steps, each diamond in the colour of the element it spends
(`loop.pe`). A combo that is an AI gene (`loop.gene`: genome `g`, `cue`, `done`, `dials`) carries a GENE badge in its
genome's colour, and its face lists what wakes it, when it is done and the dials the gene search tunes.
A loop with no loops inside (a round, a verb, a combo) says what it is from 58 px across (term, name wrapped to two
lines, three lines of description) and names itself below that.
A loop drawn under 70 px across names itself (term and name) instead of drawing its loops as unreadable circles;
zoom in and its steps and loops appear.
A stepped loop whose loops would draw under 24 px (names cut to "Ark…") lists them by name instead, in step order with
the step number, planned and proposed ones softer, "+N more · zoom in" when they do not fit; zoom in and the circles
come back. A round's kit under 190 px reads as a list: the picked vessel's verbs by element (the verbs that lead in that round
first, in bold) and a combo count, instead of a cluster of unreadable circles. On a stepped loop each loop wears the
number of the step it happens in, on the side facing that step, when its loops span two steps or more; the faint
tether from a step is drawn only when short, or for the picked loop. The fitted map sits above the loop bar.
A vessel under 90 px shows its picture and name; on the Loops view a vessel and the fleet carry no relation boxes (a
vessel is its kit; its sources are in the panel). The Journeys pane ends with **What they run into today**: each hole
a walk hits, by how many of the six hit it, where, and whether the walks with the proposals still hit it.
**All six** (from the Journeys pane) plays every persona at once, day by day: a token per player on the loop they were
last in by that day (or the smallest circle drawn round it), a cross once they have left, and a strip naming where
each one is; Today and With proposals swap in place. A single walk leaves a fading trail of the loops it came from.
Keys while either plays: space, `[` `]`, Esc.

**Edit in place**: Edit on any loop card (`L:`, not vessels, verbs, combos or kit slots) opens the Loop workbench
(`model/workbenches.yaml` `loop`): its Current, Planned and Proposed text and its steps, filled in as they stand
(`from: fact:<name>`, `from: card-steps`), with the layer you are changing. Propose sends it like every workbench;
planning and enacting it hands a session the edit to `model/loops/*.yaml` (and, for Current, the game). A workbench's
`for.not` names ids it never matches (the lore workbench skips loop places).

### 5.12 The four views on the website

On the website (`web/app`) every map is drawn by one of four views, picked in a bar: Dynamic, Circles, Grid and
Branches (Garrett, 2026-12-12). They read the same records as the page; what sizes a circle (Size by: content inside,
things, words, pictures, connections, recent, equal, and any `m` key), how pictures and words are weighed per view, how
other parents come from `r`, and how Dynamic picks and learns (votes in `atlas/viewvotes/<user>`) are in
[`web/FORMS.md`](web/FORMS.md). A generator helps them most by giving records pictures (`img`, depictions), headlines
(`hl`), measures (`m`), dates (`t`) and the relations that say what a thing is part of (`in`, `owner`, `game`).

## 6. A view

`views-out/<view>/view.json`:

```json
{
  "schema": 1,
  "id": "fleet",
  "name": "Fleet",
  "blurb": "Every vessel: its four elements, abilities, games, pilots and genes.",
  "root": "fleet",
  "order": 30,
  "kinds": {"vessel": {"label": "Vessel", "color": "#4fc1c6", "form": "orbit"}, "ability": {"label": "Ability", "shape": "circle"}},
  "status": {"built": "#5bd38a", "part": "#f7c948", "dark": "#e8452c"},
  "rels": {"code": "Code", "games": "Games"},
  "lens": "lines",
  "records": "records.json",
  "count": 412,
  "built": "2026-12-05T15:00:00Z",
  "src": ["Docs/FleetCodex/abilities.json", "Docs/LoopAtlas/model/fleet/"]
}
```

`records` is either a file with one object `{id: record}` (any view under ~20 MB) or `{"shards": N, "file":
"shards/{n}.json.txt", "hash": "fnv1a32"}` (records grouped by `fnv1a(id) % N`, each shard base64 gzip, as the Code
Atlas does; claude.ai serves no `.gz`). The code view is the Code Atlas build itself: its `view.json` points at
`code/` (the files the map already publishes).

## 7. A lens

`views-out/lenses/<lens>.json`:

```json
{
  "schema": 1,
  "id": "effort-hours",
  "name": "Effort (hours)",
  "unit": "h",
  "kind": "number",
  "rollup": "sum",
  "scale": "sqrt",
  "values": {"f:Docs/ACTIVATION.md": 12.5, "d:Assets/_Scripts/Controller/Vessel": 410},
  "by": {"f:Docs/ACTIVATION.md": {"P:Shombith": 9.0, "P:Caleb": 3.5}},
  "src": "git log, Tools/Build/froglet_atlas/views/time.py",
  "built": "2026-12-05T15:00:00Z"
}
```

`kind` is `number`, `date` (an ISO date per id; colours from old to new) or `category` (a name per id). `rollup` is
`sum`, `max`, `min`, `mean`, `latest`, `share` or `none`.

A `category` lens colours each node by its name, each name in a family of the worn colour set (never a hex). Its
optional `categories` list orders the names (the key and card read in that order) and may give each a `label`, a
`family` (`jade`, `gold`, `ruby`, `blue`, `lime`, `fire`, `amber`, `violet`, `teal`, `grey`; `check` refuses any
other) and a line `d`; names it does not list take free families, and a person id (`P:<name>`) keeps that person's
family. With `rollup: share` a container with no value of its own counts the categories among its leaves: the largest
share fills it and a ring on its rim shows every share. The key lists each category with how many nodes of the view
hold it; clicking one lights those nodes and dims the rest. The card reads `<lens name>: <category>` (a container: the
share of each).

```json
{"schema": 1, "id": "measurable", "name": "Measurement", "kind": "category", "rollup": "share",
 "categories": [{"name": "Measured", "family": "jade", "d": "Measured: the game sends an event"},
                {"name": "No plan", "family": "ruby", "d": "Blind: no plan yet"}],
 "values": {"L:arc.social": "Measured", "L:round.joust": "No plan"}}
``` `by` is optional: a per-person split the page shows as a stacked bar on
the card and as the "colour by person" mode. A lens value on an id with `x` equivalents is shared with them.

## 8. Adding a view (for the sessions feeding the atlas)

`CONTRIBUTING.md` is the longer guide (views, lenses, activity sources, workbenches, tools, terms); the short form:

1. Write `Tools/Build/froglet_atlas/views/<view>.py` with `def build(ctx) -> froglet_atlas.View`. `ctx.repo` is the
   repo root, `ctx.model` the Loop Atlas `model.json`, `ctx.code_index()` the Code Atlas index when built,
   `ctx.snapshot(<source>)` reads `Docs/LoopAtlas/views-in/<source>/`, `ctx.git(...)` runs git. Return records and
   lenses; never write files yourself.
2. Data from outside the repo (Notion, UGS analytics) goes into `Docs/LoopAtlas/views-in/<source>/` as JSON with a
   `README.md` saying how it was fetched and when. The generator reads only the snapshot, so the build runs offline
   and in CI. Never commit secrets, tokens or personal data beyond names already in `Docs/TEAM.json`.
3. Reuse ids from §2 so your nodes link up; mint new prefixes in §2 in the same PR.
4. `python3 Tools/Build/froglet_atlas check` must pass; `build --html /tmp/fa` and open `/tmp/fa/index.html` to see it.
5. Add your view to the table in §9, and its id to one shelf in `model/shelves.yaml` (`check` names a view on no
   shelf; copy the build's `shelves` into `DEFAULT_SHELVES` in the page when you change that file).

## 9. The views

| View | Root | What you zoom through | Generator | Status |
| --- | --- | --- | --- | --- |
| For you | `foryou` | Where a person starts the day: one card per person (`fy:person/<Name>`, core four first) whose brief says in sentences what waits for them, with boxes holding the real nodes: changes to their work to answer (`/approve`), open tasks assigned to them (critical, in progress, current jog first), open pull requests they wrote or are asked to review, hand-offs to them, insights in the areas, lanes, vessels and games they own, their ideas and requests waiting for a decision, what changed since yesterday (their areas first), what they worked on most and what they own. Changes to answer come in the `/approve` queue's own order (`approvals.queue_key`: loop impact first, then risky merges), and the brief names the one to answer first. Each item in those boxes notes when it changed (`rn`, `2026-12-10T14:02 · loop impact 12`): this browser keeps when it last showed the person's card (localStorage `fa.fy.seen.<Name>`), and items newer than that get a dot, counted under the name ("19 new since you last looked"). What changed (`fy:changed`) > the kind of thing (vessels, games, the atlas, systems) > each thing changed, one sentence per merged pull request. The page opens here on the signed-in person's card (or the name picked last) when no link names a view | `foryou.py` (a pass after Insights and Worked on, §4.1) | built |
| Terms | `terms` | The atlas's own words (`glossary.yaml`: finding your way, what a view is made of, how work moves, workbenches, building on the atlas, game words) and the loop ladder (layers, tiers, drivers, handoffs) | `terms.py` | built |
| Onboarding | `onboarding` | Every concept and fact needed to understand the game and the studio, on a ladder (form `ladder`): each points (`needs`) at what to understand first. A concept's card: description, examples, a five-question test drawn from generators, who passed it. Passes in the atlas database (`passes/<id>`), shown on each person's profile | `onboarding.py` + `Docs/Onboarding/concepts.yaml` | built |
| Loops | `L:era` | The Loop Atlas: era > arcs > sessions > rounds > roles > combos > verbs > pulses, three layers | `loops.py` | built |
| Code | `code` | The Code Atlas: the whole repo down to every serialized value | `code.py` (wraps `code_atlas.py`) | built |
| Fleet | `fleet` | Elements > vessels > abilities, L5 upgrades, games, pilots, AI genes, code | `fleet.py` | built |
| Games | `games` | Arcade by element, Arena, Party, Voyages > each card > its intensities, vessels, scenes | `games.py` | built |
| Systems | `systems` | Architecture: assemblies, namespaces, key systems, the topic docs that explain them | `systems.py` | built |
| Docs | `docs` | Every doc by topic > sections, with owners, freshness and the loops and code they describe | `docs.py` | built |
| Team | `team` | People > owned areas, swim lanes, hand-offs, approvals | `team.py` | built |
| Decisions | `decisions` | LOCKED rules and dated decisions by person and area; the atlas ledger | `decisions.py` | built |
| Launch | `launch` | Stages, gates, platforms, blockers | `launch.py` | built |
| Players | `players` | Personas > their journeys through the loops (now vs proposed), the economy sim | `players.py` | built |
| Tools | `tools` | Most used (the top ten skills and build tools by PRs naming them) and Skills by how often they are used (one box per rhythm: used every day, every week, this month, in the last 3 months, no use recorded) first; then one group per subject (`subjects.py`) > its skills (busiest first; uses in 30 and 90 days, last use, who asked, when created on each card), build tools, CI workflows, artifacts; lenses: uses (PRs, 90 days, the default size; 30 days), last used, lines | `tools.py` + `views-in/skills/` (`fetch_skill_usage.py`) | built |
| Risks | `risks` | Open problems: verification gaps, trunk incidents, drift, holes, proposals waiting | `risks.py` | built |
| People | `people` | Contributors > where their hours went (kinds, lanes, loops, folders), year by year, PRs, reviews given | `people.py` (from `history_atlas.py`, `HISTORY.md`; without the history, the snapshot `views-in/history/`) | built |
| Time | `time` | Years > months > weeks > days > commits; effort by kind, lane, loop and area through the years | `time.py` (from `history_atlas.py`, `HISTORY.md`; without the history, the snapshot `views-in/history/`, commit cards for its last 14 days) | built |
| Assets | `assets` | Materials by shader (a preview, colours as swatches, numbers, textures), shaders, models (a 3D viewer), prefabs, and what uses what; material-swap and asset-request workbenches start here | `assets.py` | built |
| Notion | `notion` | The Notion workspace by breadcrumb > pages and trackers, each linked (`same`) to the loops, vessels and modes it is about; lenses: pages about a thing, latest edit, page age, tracker rows per person and month | `notion.py` + `views-in/notion/` (`fetch_notion.py`) | built |
| Drive | `drive` | Froglet's Google Drive: shared drives grouped by what they hold (games and projects, media and builds, the studio, Garrett's Froglet files) > folders > documents, design sources and builds; pictures, sound, video and binaries tallied per folder; files named after a loop, vessel or mode relate (`same`); Administration and personal or legal documents show totals or no title; lenses: files, days since a change | `drive.py` + `views-in/drive/` (`fetch_drive.py`) | built |
| Case studies | `cases` | One topic traced across Drive, Notion, Figma, the repo and its history: each study > its dated events, each related (`same`) to the node it happened in; question, summary, findings and gaps on the card | `cases.py` + `Docs/LoopAtlas/case-studies/*.yaml` | built (3 studies) |
| Figma | `figma` | Every Figma design file and FigJam board the crawl opened, grouped by kind > pages and a History container (one month per group: comments, saved versions, notifications, Notion pages that link it); `same` to the loops, vessels and modes named in it, `docs` to Notion, `when` to months; lenses: last Figma activity about a thing, files about it, comments, activity per month | `figma.py` + `views-in/figma/` (`fetch_figma.py`) | built |
| Planning | `planning` | The flow charts (FigJam boards recreated in full, and charts drawn on the atlas) > roadmap stages, sections > shapes; Concepts by where the game stands > each concept. A shape is `in` its concepts, an arrow is `feeds` between shapes, a concept is `about` loops, vessels, elements and drivers; lenses: where the game stands on each shape, shapes per concept. Each chart is read and edited on `flows.html` | `planning.py` + `flows/` (`flows.py`, `import_figjam.py`) | built |
| Lore | `lore` | The world's ideas (a web), the three domains > faction types > factions > pilots (story, scene, home), places, proposed lore, open questions | `lore.py` + `Docs/Lore/` | built |
| Tumult | `tumult` | The web tabletop game in the same world: the link that brings its pilots into your crew (same accounts; an orbit from sign-in to the crew, gold steps in Tumult, cyan in Cosmic Shore), its own loops, bloodlines > trait cards, the shared paintings, the island, its server, its docs. The link also shows as a `feeds` edge in Lore (Tumult > Crews) and Systems (Links to other games), and Games lists it | `tumult.py` + `views-in/tumult/` (`fetch_tumult.py`) | built |
| Labs | `labs` | Every lab, grouped by what it decides (shipped vessels' feel and controls > one box per vessel, new vessel concepts, crystals and screen effects, colour, creatures and ecology research, the lab kit) > each lab: what it decides, `labFor` the things it decides for, `uses` the Ideas view's `exp:` rigs it runs on, `docs` its write-ups, where its page lives; a lab with a page has `run` (Run it here). Lens `lab-mb`. The build writes every lab page kept in the repo beside the atlas as `labs/<id>.html` (`froglet_atlas/labs.py`; `froglet_atlas labs` lists where each lives) | `labs.py` + `Docs/LoopAtlas/labs/labs.yaml` | built |
| Ideas | `ideas` | Sparks (a tree per origin > ideas > their branches) and Experiments (by vessel or game > compute searches, sims, lab rigs, with what they test and where results are written up) | `ideas.py` | built |
| Tests | `tests` | The test queue (track: card requests, then the QA backlog by block), playtests by build, edit-mode suites by system with the code they cover, CI's last runs, Amoebius test scenes by element and game with their last sign-off | `tests.py` + `views-in/ci/` (`fetch_ci.py`) + `Port/tools/amoebius_scenes.py` + `Docs/QA/scene_signoffs.jsonl` | built |
| Tasks | `tasks` | The team's project management (moved from Notion, `TASKS.md`): Open work by jog (the current jog first) > status > each task (`owner` the people, `worksOn` the vessels, modes and loops it names, `in` the call it came from); Finished; Team calls. Lens `open-tasks`. Edited live on the Tasks page (`tasks.html`) | `tasks.py` + `views-in/tasks/` (`fetch_tasks.py`) | built |
| Studio | `studio` | Open PRs by person (CI halos, the code they change; tokens on every view) and the atlas's own measures | `studio.py` + `views-in/studio/` (`fetch_studio.py`) | built |
| Instrumentation | `data` | Event families > events (sent, or proposed by a loop's `measure`), KPIs, and **Blind spots: the plan to measure every loop** (`instrumentation-plan.yaml`): its headline counts the Current loops no sent event counts, the proposed events (Proposed layer) in order of value, each with when it fires, its parameters, the code moment (`code` relation to `m:`/`f:`, checked to still exist on every build) and the loop step it marks, then one card per loop grouped by what closes it (countable today by splitting a sent event, waiting on an event with its code moment found or not, no plan); `measures` links to loops (a covered round loop is measured by `game_completed`/`game_started` split by `game_mode`; party cards count as `round.party`); live lenses by mode, vessel and loop, `instrumented`, and `measurable`, the work left to measure every Current loop in every view (0 measured, 1 countable today by a split, 2 event and code moment found, 3 code moment to find, 4 no plan; the brightest ring is the blindest) | `data.py` + `instrumentation.yaml` + `instrumentation-plan.yaml` + `views-in/analytics/` (`fetch_analytics.py`) | built; live numbers wait on a key |
| Canon | `canon` | The laws every part of the game answers to (by theme; each `abstracts` its ledger rules, `cites` dated sources in every medium, `governs` what it applies to), Findings on the Proposed layer (by kind; each `breaks` a law and is pinned with `riskTo`/`questionOf` to its cards), the Checks with what they found, the element grammar (a verdict per ability slot) and the 2025 board's faction work; lens `canon-tension` | `canon.py` + `Docs/Canon/` (`froglet_atlas canon`) | built (15 laws, 21 findings) |
| Insights | `insights` | Findings no single source could give, computed on every build by crossing the views (`insights.py`, run after `near`): grouped by the action they ask for (promised to players but untested, played but not measured, the canon and the game disagree, uneven across the fleet and roster, designed but never built, docs out of date with the code (files, C# types and members the code no longer has, from `git grep` and `git log -M`), LOCKED rules the code has moved on from (commits after the rule's date to the files it names, by people other than its owner), skills that send Claude to dead ends, ideas everyone forgot, work outside the repo with no home in the canon, probably the same thing never linked (close neighbours that also share a name word), dangling links, and lessons to teach: a kind of finding seen in many places, with the skill to amend, the rule to add and the check that would catch the next one), strongest first; each is one sentence, `flags` the nodes it is about (their cards list it under "Insights") and says what to do. Its card offers the **Act on this insight** workbench (workbenches.yaml `insight`): a proposal prefilled from the finding (`from: fact:Do this`, area from the card's `Area` fact), written to `requests` only. A merged PR or commit no view holds (`pr:`, `commit:`) is not counted as dangling: the page opens it on GitHub. Lenses `insights` (open findings per node) and `insight-severity`. `froglet_atlas insights` prints the top of the list for the daily steward | `insights.py` (not a view generator: it reads every other view) | built |
