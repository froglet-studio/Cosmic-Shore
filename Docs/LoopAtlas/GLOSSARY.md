# Froglet Atlas glossary

<!-- Generated from glossary.yaml by `python3 Tools/Build/froglet_atlas terms --write`. Edit the YAML, not this file. -->

Garrett, 2026-12-09: "we need the terminology so others can work on this and add their features and tools too." These are the words the atlas's pages, docs, tools and skills use. Use them in UI labels, docs, commit messages and prompts; reuse one before minting a new one, and add a new one to `glossary.yaml` in the PR that needs it. **Also known as** lists older or informal words that mean the same thing: fine in old text, not in new UI. **Avoid** phrases are flagged by `froglet_atlas terms`. The same terms are a view of the atlas (Terms), beside the loop ladder from `model/vocabulary.yaml`. How to add a view, a lens, a workbench or a tool: `CONTRIBUTING.md`.

## Finding your way

The page and how you move around it.

| Term | What it is | Where it lives | Also known as |
| --- | --- | --- | --- |
| **Froglet Atlas** | The one page where everything Froglet is reached by zooming, switching between views, with workbenches for changing things. "The atlas" for short. It is the claude.ai artifact https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw. See: view, workbench, Loop Atlas. | index.html (Docs/LoopAtlas/page/froglet.template.html), Tools/Build/froglet_atlas | the map, the loop map. Avoid: not "Froglet atlas" |
| **Loop Atlas** | The model of Cosmic Shore's gameplay loops (the YAML in Docs/LoopAtlas/model) and the view that shows it. The atlas grew out of it; the name stays for the loops model, the Loops view and the /loop-atlas skill. See: Froglet Atlas, classic map, model. | Docs/LoopAtlas/model/, Tools/Build/loop_atlas.py, view `loops` |  |
| **classic map** | The first Loop Atlas page, still served beside the atlas as loops.html. The Loops view opens it. See: Loop Atlas. | loops.html (Docs/LoopAtlas/page/atlas.template.html), `loop_atlas.py build --html` |  |
| **Code Atlas** | The whole repository as zoomable containers, down to every serialized value; the Code view and the Code container on loops, vessels and abilities. See: view, container. | Docs/LoopAtlas/CODE.md, Tools/Build/code_atlas.py, code/ beside the page |  |
| **view** | One way of slicing the studio, chosen in the view picker (Loops, Code, Fleet, Games, People, Time, ...). A view is a tree of nodes under one root. See: view picker, record, view generator. | views-out/<view>/view.json, Tools/Build/froglet_atlas/views/<view>.py, VIEWS.md section 9 | tab |
| **view picker** | How you choose a view. The top bar names the view you are in (with its shelf) and the views you used last; clicking the name, or pressing V, opens every view on its shelf, with the atlas's other pages beside them. See: view, shelf, workbench. | page/froglet.template.html (view picker), model/shelves.yaml | view tabs, the switcher, All views |
| **shelf** | One group of views in the view picker, named for the question its views answer (The game, How it is made, What happens next, Who and when, Where it is written). Every view sits on exactly one shelf. See: view picker, view. | Docs/LoopAtlas/model/shelves.yaml -> atlas.json `shelves`; `froglet_atlas check` names a view on no shelf |  |
| **For you** | The view the atlas opens on when it knows who you are. Your card says in sentences what waits for you (changes to your work to answer, tasks, pull requests, hand-offs, insights in your areas, ideas waiting for a decision) and what changed since yesterday; each box holds the real cards, one click from the view that owns them. See: shelf, view, insight. | Tools/Build/froglet_atlas/foryou.py -> views/foryou; the page's landForYou picks the signed-in person | your day |
| **node** | One thing drawn on the atlas as a circle (a vessel, a loop, a file, a person, a week). Every node is a record with a canonical id, so the same thing can be a node in many views. See: record, container, canonical id. |  | circle, place |
| **container** | A node that holds other nodes. You zoom into a container to see what it holds; containers nest without end (semantic zoom). The Fleet view's vessel is a container of its abilities, games, pilots and code. See: node, zoom, relation box. |  | ring |
| **zoom** | Moving into a container (or back out). The atlas has no links to follow and no floor; you get anywhere by zooming, and the same thing is found in many places (equivalent places). See: container, equivalent. |  | dive, fly to |
| **depiction** | The pictures a kind of node shows at each zoom depth, from where the game keeps them (a silhouette at a glance, the game's icon at name size, the art or the turning model at card size, detail up close). Declared in model/depictions.yaml; `froglet_atlas visuals` lists the gaps. See: zoom, card. | Docs/LoopAtlas/model/depictions.yaml | pictures by zoom depth |
| **card** | The panel beside the canvas (a bottom sheet on phones) that describes the selected node, lists its relations, says which other views hold it ("Also in") and carries its buttons, such as the one that opens a workbench. See: node, Also in, workbench. |  | panel |
| **Also in** | The card's list of other views that hold the same thing; one tap switches view and keeps you on it. See: canonical id, equivalent. | froglet.template.html alsoIn(), atlas.json xref |  |
| **relation box** | A container on a node that holds its related nodes, one box per relation (Code, Docs, Owner, Did, Games ...). The related nodes are the real nodes, so you keep zooming into them. See: relation, container. | record `r`, the view's `rels` labels | box |
| **group** | A container the page or a generator makes only to keep a crowded container readable (by family, by element, by the flow chain, folder, fact or relation its things share). Its id starts `bucket:` and it is never linked from another view. Name a group by what is in it, never by an alphabetical range or by size ("the other N"); when nothing groups the things, show them as an index instead. See: container. | View.bucket(), `bucket:` ids | bucket |
| **index** | The form a crowded container takes when nothing its things share groups them well - every thing in one grid of equal cells, its name written under it, biggest first when they are sized, else by name. Never a chain of "the other N" circles. See: group, container. | layoutIndex() in froglet.template.html, form `index` |  |
| **rows** | The form a container takes when its generator gives its things an order (the current jog first, then the next) - laid out in that order, left to right and top to bottom, sized by weight, never shuffled by packing. See: timeline, container. | layoutRows() in froglet.template.html, form `rows` |  |
| **headline** | One short line of what a container holds (counts, state, who), written by its generator as `hl` and drawn under its name while its things are too small to read. See: group, container. | headlineOf() in froglet.template.html, record key `hl` |  |
| **timeline** | The form a container of 4 to 26 dated things takes when it has no form of its own - its things strung along one axis in date order, alternating above and below it, with month or year marks, so "what happened when" reads at a glance instead of as a packed blob. See: index, container. | layoutTimeline() and drawTimeline() in froglet.template.html, form `timeline` |  |
| **lens** | A measure that colours (and optionally sizes) every node of any view, rolled up through the tree, such as effort hours, commits, lines or open risks. Picked in the Lens menu. See: measure, view. | views-out/lenses/<lens>.json, a record's `m`, VIEWS.md section 7 | colour by |
| **arrange** | Pick how a container lays out what it holds (Packed, Web, Ladder, Tree or Rows) from the card's Arrange row. The choice is kept in your browser; the view's usual form is marked. See: container, unravelled tree. | page/froglet.template.html arrangeHTML, formOf; localStorage fa.arr |  |
| **unravelled tree** | A card's connections grown into a tree you unfold branch by branch. A thing reached twice shows again where it is reached (marked with a repeat sign), so a graph with loops never folds the tree back; an edge coloured by view crosses into another view, a bridge to the same thing there. See: arrange, view, node. | page/froglet.template.html unravelHTML |  |
| **Find** | The search box over every loaded view's names, tags and ids. |  |  |
| **dictionary** | The atlas as a lookup for people and agents on the website. Every record by its id, one search over all of them, and this glossary, answered by the website's API and as MCP tools that Claude Code sessions and the Amoebius agent call instead of re-reading the repo. See: Find, record, canonical id. | `/api/find`, `/api/define/<word>`, `/api/node/<id>`, `/mcp` (web/server/src/know.js, mcp.js); files from froglet_atlas/know.py; web/KNOW.md |  |
| **layer menu** | The menu that dims nodes not on the chosen layer (All, Current, Planned, Proposed). See: layer. |  |  |
| **Planning view** | The view that holds the flow charts and what they mean, read against the game. Each shape is linked to the loops it plans and marked with where the game stands on it. See: flow chart, chart concept, roadmap stage. | Tools/Build/froglet_atlas/views/planning.py |  |
| **closest across sources** | The few cards in other views a card shares the most specific links with, worked out by the build even when no one linked them, so you can go from any card to the most related thing in another medium. | `near` relation, written by `froglet_atlas build` |  |

## What a view is made of

The contract every view generator keeps (VIEWS.md).

| Term | What it is | Where it lives | Also known as |
| --- | --- | --- | --- |
| **record** | The data behind a node; one entry in a view's records, with a kind, a name, its parent and children, relations, facts, measures, layer and status. See: node, canonical id. | VIEWS.md section 3, View.add() |  |
| **canonical id** | An id that says what a thing is, not where it sits (`V:Squirrel`, `L:arc.activation`, `P:Garrett`), so two views showing the same thing use the same id. The prefix is the kind of thing. See: equivalent. | VIEWS.md section 2 | id |
| **equivalent** | Two ids for the same thing (`V:Squirrel` and `L:vessel/Squirrel`), or two places where the same node sits. Their cards and lenses merge. See: canonical id, zoom. | record `x` |  |
| **kind** | What sort of node a record is within its view (vessel, ability, doc, person, week); the view gives each kind a label and colour. | record `k`, view `kinds` |  |
| **relation** | A named link from one node to any node in any view (code, docs, owner, by, uses, feeds, measures ...). The build writes the reverse end. See: relation box. | record `r`, VIEWS.md section 4 |  |
| **measure** | A number on a node (lines, commits, hours, events, players). Any measure can be used as a lens. See: lens. | record `m` |  |
| **view generator** | The Python that builds one view from the repo or a snapshot. It returns records and lenses and writes no files. See: view, snapshot. | Tools/Build/froglet_atlas/views/<view>.py, `def build(ctx)` |  |
| **snapshot** | Data from outside the repo (Notion, analytics) committed as JSON so the atlas builds offline and in CI. See: view generator. | Docs/LoopAtlas/views-in/<source>/ with a README.md on how and when it was fetched |  |
| **model** | The YAML under Docs/LoopAtlas/model, the source of truth for loops, vessels, items and reworks. Pages and model.json are built from it, never edited by hand. See: Loop Atlas. | Docs/LoopAtlas/model/, model.json (generated) |  |
| **canon** | The laws every part of the game answers to (Docs/Canon/), each abstracted from the rules and sources it generalises, with their dates; and the findings and checks that show where the game departs from them. The Canon view draws it; a card a law applies to lists it under "Canon". See: law, finding. | Docs/Canon/, `froglet_atlas canon`, views/canon.py |  |
| **law** | One sentence of the canon that several existing rules turn out to be instances of, so it can be applied where nobody has said it yet. Not a new rule; an owner's decision is still what makes it canon. | `law:<slug>` in Docs/Canon/laws.yaml |  |
| **finding** | A place where the game departs from a law, with dated evidence from every medium it shows in. Findings live on the Proposed layer and are pinned to the cards they are about; an owner decides what to do with each. | `finding:<slug>` in Docs/Canon/findings.yaml |  |
| **insight** | One sentence the atlas learns by crossing views that no single source could tell (a card players pick that no test covers, a loop the journeys pass through that no event counts, a doc that names a file that is gone), with the nodes it is about and what to do. The Insights view groups them by the action they ask for; a card an insight names lists it under "Insights", and the lens "Open insights" lights up every node that carries one. Not a canon finding, an insight is computed on every build and disappears when its cause is fixed. See: detector, finding, closest across sources. | `insight:<detector>/<slug>`, Tools/Build/froglet_atlas/insights.py, `froglet_atlas insights` |  |

## How work moves

Layers, the steps that move an idea between them, and who may take each step (PROCESS.md).

| Term | What it is | Where it lives | Also known as |
| --- | --- | --- | --- |
| **layer** | Which version of the studio a node is on. There are three, and each is a kind of work. See: Current, Planned, Proposed. | record `ly`; data keys `now`, `plan`, `prop` (`x` = only Proposed) |  |
| **Current** | The layer that is the game (or studio) today. Changing it is development, and only building changes it. See: layer, enact, done. | data key `now` | Now. Avoid: not "Now layer"; not "graduate to Now"; not "reach Now"; not "reaching Now"; not "Now is rewritten"; not "rewrite Now"; not "Now's status" |
| **Planned** | The layer of what the team decided and has not built. Changing it is planning, done by people with the Plan or Initiate role, and by the area's owner where the area has one. See: layer, plan. | data key `plan` |  |
| **Proposed** | The layer of suggestions, insights and fills for holes. Changing it is brainstorming; anyone with the Propose role or more may, Claude included. See: layer, propose, hole. | data key `prop`, `in: x` |  |
| **graduate** | To move an idea up a layer, Proposed to Planned to Current. Every move is a step and is logged in the ledger. See: propose, plan, enact, ledger. |  |  |
| **propose** | The step that puts an idea on the Proposed layer. Needs nobody's yes. | `loop_atlas.py propose`, `idea`, `propose-rework`; the Propose button | brainstorm |
| **plan** | The step that moves an idea to Planned. A person's decision; a session records whose word it was. | `loop_atlas.py plan`; the Plan button (editors) |  |
| **enact** | The step that decides to build something and opens its build order. A person's decision. See: build order, start. | `loop_atlas.py enact` (alias of `develop`); decisions `step: develop`; the Enact button | develop, Build (old Board button) |
| **start** | The step a session takes when it begins building a build order on a branch. | `loop_atlas.py start --branch` |  |
| **Start in Claude** | The button that starts a Claude Code cloud session with an item's prompt in one click, instead of copying the prompt to paste. Enact presses it for you; every "Prompt copied" bar offers it. It fires one scheduled task per person ("Froglet Atlas: start from the atlas"), made on their first click; never delete that task, it would delete every session it started. See: enact, start. | `Docs/LoopAtlas/page/start.js` (`window.FrogletStart`); the artifact's `mcp` declaration (Claude Code Remote) |  |
| **done** | The step in the PR that lands the change; it rewrites Current and closes the build order. | `loop_atlas.py done --status built/part/signed` |  |
| **drop** | The step that removes a proposal or a build order; the reason stays in the ledger. | `loop_atlas.py drop --why` |  |
| **build order** | An enacted change the game does not have yet. Queued, then building on a branch, then closed by done. See: enact, start, done. | a loop's or item's `build` (`s: queued/building`), BOARD.md |  |
| **hole** | An open question about a loop, with a proposed fill when someone has one. | a loop's `holes` |  |
| **item** | A piece of product work outside the gameplay loops, in an area (Game, App, AI, Art and sound, Launch, Tooling). It moves through the layers like a loop. | model/items.yaml, `loop_atlas.py idea` | idea |
| **Board** | The work list of the atlas, every build order, plan and proposal by area, where anyone asks and an editor decides. Also written to BOARD.md. "Board" never means the database. See: atlas database. | BOARD.md (generated), the Board view of the classic map | Avoid: not "The board refused it"; not "Board not connected"; not "Board not reachable" |
| **atlas database** | The artifact's shared store that the atlas's pages write to (notes, requests, decisions, verdicts, applied). A request asks; only a decision, which only an editor can write, moves anything. See: request, decision, steward run. | collections notes, requests, decisions, verdicts, applied/<id> (PROCESS.md, "From the map") | the map's database |
| **request** | A row someone with the Propose role or more writes to add an idea or ask for a step (propose a rework, ask to plan or enact). An ask moves nothing alone. | database `requests` |  |
| **decision** | A row that takes a step (plan, enact, drop), written by an editor in `decisions` or by anyone whose role allows it in their own signed move. The steward applies it only if the author's role allows the step. | database `decisions`, `moves/<author id>` |  |
| **role** | What a person may do on the atlas, one of four, each with the steps before it. View reads; Propose adds to the Proposed layer and asks; Plan graduates to Planned; Initiate enacts and runs builds (the core team). Someone not on the roster gets no access by default. See: roster, signed move, steward run. | model/access.yaml, ACCESS.md, `froglet_atlas access`, views/access.json |  |
| **roster** | The list in model/access.yaml of each person, their role and their ids on claude.ai, the website and GitHub. Changing a role is a PR to it. See: role. | access.yaml `people` |  |
| **signed move** | A plan, enact or drop kept in the author's own database document, which only they can write, so its author is its path. How someone with Plan or Initiate who is not an editor of the artifact takes a step. See: decision, role. | database `moves/<author id>`, a list of steps |  |
| **editor** | A person who may edit the atlas artifact, and so write decisions directly. Today the model's owner, Garrett. Being an editor is claude.ai's sharing level, not a role; the steward still checks the editor's role. See: owner, role. |  |  |
| **owner** | The person who decides for a piece of the model (the model's owner, an area's owner in Docs/TEAM.json). |  |  |
| **steward run** | The daily scheduled session that applies the database's decisions to the model, proposes what it found, takes one build order, opens the PR and republishes the atlas. | /loop-atlas section 8 |  |
| **ledger** | One line per step taken (who, what, when), appended by the tool, never edited. | Docs/LoopAtlas/ledger.jsonl |  |

## Workbenches

Pages of the atlas where you change one kind of thing, not only look at it.

| Term | What it is | Where it lives | Also known as |
| --- | --- | --- | --- |
| **workbench** | A page of the atlas where you edit one kind of thing and send the edit through propose, plan and enact, with the prompts that build it. It opens from the view tabs and from the card of every node it can edit, and it writes only to the atlas database. See: Vessel workbench, rework, work order. | Docs/LoopAtlas/page/<thing>.template.html, CONTRIBUTING.md "Add a workbench" | Avoid: not "work bench" |
| **Tasks page** | The atlas page where the team does its project management (moved from Notion on 2026-12-11) - a board by status, a list, everyone's open work, jogs, and the calls inbox. Every change is live for everyone and kept in the atlas database; the daily steward run folds it into the repo. See: task, jog, calls inbox, atlas database, build order. | tasks.html (page/tasks.html), Docs/LoopAtlas/TASKS.md, Tools/Build/froglet_atlas/fetch_tasks.py | task board |
| **task** | One piece of work on the Tasks page - a title, a status, who it is assigned to, a priority, a jog, and what in the game it is about. Not a build order (that is a Planned item being built) and not a scheduled task. See: Tasks page, jog. | the atlas database tasks/<id>; Docs/LoopAtlas/views-in/tasks/tasks.json; id pm:<id> in the atlas | issue, ticket |
| **jog** | Froglet's sprint - a stretch of work the team plans tasks into (Q4J3, Sprint, Vlater for later). One jog is the current jog. See: task. | the atlas database taskmeta/jogs; id jog:<name> | sprint, milestone |
| **calls inbox** | The part of the Tasks page where a team call's notes are pasted, each line is marked (make task, send to Garrett/Caleb, update document, addressed, ignore), and Claude drafts tasks from the marked lines for a person to confirm. See: task, Tasks page. | tasks.html "Calls inbox"; the atlas database calls/<id> and triage/<id> | notes staging area |
| **flow chart** | A board of sections, shapes and arrows that lives in the atlas (Docs/LoopAtlas/flows/<slug>.yaml) and is read, searched and edited on flows.html. The studio's FigJam boards are recreated as flow charts, and new ones are drawn there; FigJam is retired for them. An edit is proposed and planned like any other change. See: Planning view, chart concept, workbench. | flows.html (page/flows.template.html), Tools/Build/froglet_atlas/flows.py, import_figjam.py, FLOWS.md | board, FigJam board |
| **chart concept** | One idea a flow chart carries (the XP track, omnicrystals, factions), found on its shapes by their text, joined to the loops and drivers it is about, with where the game stands on it today (built, part, changed, absent, dropped). Not an Onboarding concept. See: flow chart, roadmap stage, concept. | Docs/LoopAtlas/flows/concepts.yaml (concept:<id>) |  |
| **roadmap stage** | A stage a flow chart's roadmap names (Open Beta, Early Access, Full Release), with how much of what it plans is in the game, from the standing of the chart concepts on its shapes. See: chart concept, flow chart. | Docs/LoopAtlas/flows/<slug>.yaml `stages` |  |
| **Vessel workbench** | The workbench for a vessel's ability matrix. See: ability matrix, rework. | vessels.html (page/vessels.template.html), Tools/Build/vessel_rework.py |  |
| **ability matrix** | A vessel's elements against its abilities, what each does, its trigger, what more of the element changes, the loop shape and the level-5 upgrade. | model/rework.yaml fields, Assets/Resources/ElementalAbilityMaps |  |
| **rework** | A change to one vessel's ability matrix, moved through the layers like a loop. | fleet/<Vessel>.yaml `reworks`, ids `rw-<vessel>-<id>` |  |
| **work order** | One prompt of an enacted change, for one area, naming the skill that does it. A workbench's change becomes an intro plus work orders. | model/rework.yaml, Docs/LoopAtlas/reworks/<id>.md | prompt |
| **studio** | A separate artifact for tuning and trying things (the Vessel Studio). A studio is the source of truth for what it tunes; a workbench edits the model and sends work. See: workbench. | /vessel-studio |  |
| **Amoebius test scene** | One arcade or arena game at one intensity, ready to fly in Amoebius (no Unity) from a link, or to render with stills and a pass/fail smoke verdict. Shown under a card's Test scenes and in the Tests view. See: feel check, sign-off. | `scene:<Mode>/I<n>` ids; `Port/tools/amoebius_scenes.py`; links `amoebius://play/<Mode>?i=&p=` |  |
| **feel check** | A person flying an Amoebius test scene for a minute against its checks (per element and mode), to judge what no automated test can. See: Amoebius test scene, sign-off. | `Port/tools/amoebius_scenes.yaml` |  |
| **sign-off** | A person's verdict on one test scene for one build (feels right, something is off, broken), written from the card. Off or broken also queues a test request. See: Amoebius test scene, feel check. | `requests` row `step: signoff`; `Docs/QA/scene_signoffs.jsonl` (`Tools/Build/scene_signoffs.py`) |  |

## Building on the atlas

What a contributor writes to add a view, a lens, a workbench or a tool.

| Term | What it is | Where it lives | Also known as |
| --- | --- | --- | --- |
| **skill** | A Claude routine in .claude/skills/<name>/SKILL.md, run as /<name>. Shown in the Tools view. | `skill:` ids |  |
| **lab** | A prototype a designer looks at or flies to decide a mechanic before it is built in Unity (/labmaker). Shown in the Labs view, where a lab with a page runs beside the atlas; a vessel's or system's card lists its labs. See: skill, build tool. | `lab:` ids, Docs/LoopAtlas/labs/labs.yaml, .claude/skills/labmaker/CATALOG.md |  |
| **build tool** | A script or package under Tools/Build that builds, checks or writes something. Shown in the Tools view. | `tool:` ids | tool |
| **contract** | The written rules a view, lens or workbench keeps so the atlas can load it. VIEWS.md and views.schema.json are the views' contract; `froglet_atlas check` enforces it. |  |  |
| **republish** | Sending the built pages to the atlas artifact's same URL. Never a second atlas. | /loop-atlas section 6 |  |
| **detector** | A function in insights.py that reads every built view and returns insights of one kind (untested, blind, docs, designed, forgotten, homeless, twins, dangling, uneven, canon). A new cross-source check is a new detector. See: insight. | `det_<name>` in Tools/Build/froglet_atlas/insights.py (DETECTORS) |  |

## Learning on the atlas

The Onboarding view, where every concept and fact of the game has a node, and the tests and profiles that go with it (Docs/Onboarding/README.md).

| Term | What it is | Where it lives | Also known as |
| --- | --- | --- | --- |
| **Onboarding view** | The atlas tab that holds every concept and fact needed to understand Cosmic Shore and how Froglet builds it, each pointing at what to understand first, bottom row first. Built from Docs/Onboarding/concepts.yaml. See: concept, fact, prerequisite, concept test, profile. | views/onboarding.py, `learn:` ids | Onboarding tab, Lillypad |
| **concept** | An idea that can make examples and questions without end, the way the Pythagorean theorem never runs out of triangles. Its card holds a description (what it is, what it does, how to use it), examples, a test and the people who passed it. See: fact, concept test. | Docs/Onboarding/concepts.yaml |  |
| **fact** | A statement on the Onboarding view, presented on the assumption that you understand what it points to. It has no test. See: concept. | Docs/Onboarding/concepts.yaml (`kind: fact`) |  |
| **prerequisite** | What must be understood before a concept or fact. The Onboarding view draws it as an arrow from the node to its prerequisite (the `needs` relation; the reverse is "Unlocks"). | `needs` / `neededBy` |  |
| **concept test** | Five questions drawn at random from a concept's question generators. All five right is a pass. See: pass. | Tools/Build/froglet_atlas/onboarding.py, the page's `QZ` | test |
| **pass** | Getting all five questions of a concept test right. A pass is kept in the atlas database under your own id (`passes/<your id>`, which only you write) and shows on your profile and on the concept's card. | the atlas database, `passes` |  |
| **profile** | A person's page on the atlas, opened from the header or from a name under "Passed by". It shows what they learned (their passes and what they are ready for next), what they did on the atlas (comments, requests, decisions), their saved views (yours only) and their history in the repo. | header ◎ Profile; `openProfile` in the page |  |

## Game words the atlas leans on

The game's own words, defined where the game defines them. The loop ladder (Pulse to Era), drivers and handoffs live in model/vocabulary.yaml and show in the Terms view beside these.

| Term | What it is | Where it lives | Also known as |
| --- | --- | --- | --- |
| **vessel** | A ship class a player flies (Squirrel, Sparrow, Manta ...). Its kit is four elemental abilities. | `V:` ids, Docs/LoopAtlas/model/fleet/<Vessel>.yaml | hull |
| **element** | Time, Charge, Mass or Space (and Omni). Each ability belongs to one, and the element's level scales it. | `E:` ids |  |
| **ability** | What a vessel does for one element. On the loop ladder it is a Verb. | `A:<Vessel>/<Element>`, equivalent to `L:verb/<Vessel>/<Element>` | verb |
| **game** | An arcade, arena or party game, by its card. Each element of a vessel has its game. | `G:` ids | mode, card |
| **crew** | The pilots who fly for you, one for each of the eighteen callsigns (lore, 2026-12-09). Every player owns a unique crew and no pilot is in two crews; you recruit into it, and a faction's standing (Stranger, Known, Trusted) is how far that faction trusts your crew, not the crew itself. Never a group of players (the 2025 board's "crew" of up to six players in a faction is the party or a domain's team now), and never a two-seat hull (that is a crew vessel). See: squad, crew vessel. | `lore:crew` (Docs/Lore/world.yaml), Tools/Build/pilot_art/roster.py, Docs/Pilots/CALLSIGNS.md, `L:arc.crew` |  |
| **crew vessel** | One vessel class with two seats (two subvessels two people, or a person and an AI, fly separately) that takes one squad slot and is balanced as one vessel, such as the Goby and Pistol. Always the whole phrase; "crew" alone is the pilot roster. See: vessel, squad. | ICrewSeat, SO_Vessel.CrewNames, .claude/skills/duo-vessel/SKILL.md, Tools/Build/check_crew_vessels.py | duo vessel, two-in-one. Avoid: not "duo vessel" |
| **squad** | The three vessels you take into a match or a voyage, each with its element, one pilot from your crew and an artifact (Garrett, 2026-10-27, a twelve-card deck). Not the crew (your whole roster), not a party (the friends you play with) and not creatures you tamed (that is a leash). See: crew, crew vessel. | Docs/Pilots/CALLSIGNS.md, Docs/Pilots/ARTIFACTS.md, `SquadCloudData` (key `SQUAD_DATA`) | Avoid: not "tamed squad" |
| **domain** | A side's allegiance. There are three playable domains, Jade, Ruby and Gold, and Blue means no team or neutral; every faction type belongs to one (lore, 2026-12-09). A domain is shown by its colour but is not a colour, and never stands for an element. The six families a colour set is sorted into are colour families, not domains. See: colour family, element. | `Domains` enum, `GameDataSO.ActiveDomains`, `lore:domains` (Docs/Lore/world.yaml), `law:three-domains` |  |
| **colour family** | One of the six regions of colour (Fire, Gold, Lime, Jade, Blue, Ruby) that every colour a colour set uses falls into, with a forbidden band between them (shaped by Garrett on 2026-10-31). Three of them share a name with a domain; the family is the colour, the domain is the side. See: domain. | Docs/VesselModels/COLOR_DOMAINS.md, Docs/VesselModels/colour_domains.json, Tools/Build/colour_domains.py | colour domain. Avoid: not "colour domain"; not "color domain"; not "six domains" |
