# Flow charts (the Planning view)

The studio's boards live in the atlas now. Every FigJam board the atlas could open is recreated in full (sections,
every shape with its text, colour and place, every arrow) as a **flow chart** in `Docs/LoopAtlas/flows/<slug>.yaml`.
You read, search and edit it on the atlas's **Flow charts** page (`flows.html`), and new charts are drawn there too.
FigJam is retired for these boards: its link stays on each chart as history, not as the place to edit.

A chart is not only a picture. `flows/concepts.yaml` says what the charts **mean**: each **chart concept** (the XP
track, omnicrystals, factions, the Ark screen...) finds the shapes that carry it, links them to the loops, vessels,
elements and drivers it is about, and says where the game stands on it today. That is how a chart becomes a roadmap
you can read against the game: every **roadmap stage** a chart names (Open Beta, Early Access, Full Release) shows
how much of what it plans is in the game.

## Reading a chart

- Open the atlas, press **Flow charts** in the tabs (or **Edit** on any `flow:` card in the Planning view).
- The left panel opens with **What this board plans**: how far the game is on the whole board (built counts 1,
  partly built or done differently ½) and its concepts, most-drawn first, each with its standing. Press one to see
  its shapes coloured by where the game is.
- A board drawn without sections still has parts: every clump of shapes joined by arrows or drawn close together is
  a **part of the board**, outlined and named on the chart (readable at any zoom) and listed in the left panel. A part
  is named from its own heading or most-connected shape, a textless one by what is drawn ("Sketch: 7 violet and 9
  light-blue circles"), or by a person (`parts` below). Its card says what it plans and where the game stands on it.
  `flows.html#<slug>/r3` opens part r3.
- Drag to pan, scroll or pinch to zoom, **Fit** (or `1`) to see it all. The left panel lists the roadmap stages,
  the sections and every chart; the find box searches the chart.
- **Where the game is** colours every shape by its concept's standing: ✓ in the game, ◐ partly built, ↻ done
  differently now, ○ not built yet, ✕ decided against. Shapes no concept reads are dimmed.
- Click a shape: its card says what it means, what the game has today, what joining the two shows, and links to the
  loops and drivers in the atlas, the arrows in and out, and the retired FigJam original.
- **Current** is the chart as saved; **Planned** adds the changes someone planned; **Proposed** adds every proposed
  change, live, as people send them.

## Editing

Press **Edit**. Select and drag to move (a section carries what is in it), drag the corner to resize, double-click
to change text, pick a shape and colour on the card. The toolbar places a **Shape**, **Sticky**, **Text** or
**Section**, and **Arrow** joins two shapes. `Delete` removes, `Ctrl+Z` undoes, `Esc` stops a tool. On a concept's
card, **Update where the game stands** changes its standing (this is how the roadmap moves).

Your edits are a draft in your browser until you send them:

| Button | Who (model/access.yaml) | What happens |
| --- | --- | --- |
| Propose | `flow`: Propose and up | a `requests` row `{step: flow, flow, name, note, ops, std}`; everyone sees it on the Proposed layer at once |
| Propose and plan | `plan`: Plan and up | the same, plus a plan decision on the change |
| Plan it / Drop | `plan` / `drop` | on someone else's proposed change, in the chart's card |
| Download YAML | anyone | the chart with your edits, for the repo |
| Copy prompt | anyone | a prompt for a Claude session to write the edit into the repo |

The steward (`/loop-atlas` section 8) files a proposal as `flows/changes/fl-<slug>-<6>.json` (`loop_atlas.py gather`
then `apply`); a plan decision writes its ops into the chart, and its standing edits into `concepts.yaml`. Planning is
a person's decision, never Claude's. A new chart is a change on a chart that does not exist yet (`new` names it).

## The file

One section, shape or arrow per line, so a change diffs as the lines it touched (each line is JSON, which is YAML):

```
schema: 1
id: "how-players-get-do-learn"            # the slug: file name, flows.html#<slug>, flow:<slug>
name: "How players get, do, and learn things"
section: "planning"
origin: {"tool": "figjam", "key": "...", "url": "...", "authored": ["2025-07-09", "2025-08-26"], "imported": "..."}
status: {"age": "...", "standing": "...", "use": "..."}   # how old it is and how far to trust it
legend: {"title": "...", "fills": {colour: meaning}, "shapes": {shape: meaning}}
stages: [{"id", "order", "name", "when", "note", "sections": [section ids], "boxes": [[x0, y0, x1, y1]]}]
parts: [{"at": [x, y], "name": "...", "note"?: "..."}]   # a person's name for the part holding that point
sections:
- {"id", "name", "x", "y", "w", "h", "fill"?, "in"? (parent section), "group"? (a FigJam group: no frame drawn)}
nodes:
- {"id", "s" (shape), "t" (text), "x", "y", "w", "h", "fill"?, "in"? (section), "by"? (sticky author), "hidden"?}
edges:
- {"id", "a", "b" (shape or section ids), "cap"? (none | start | both; default end), "t"? (label)}
```

Shapes: the FigJam set (`SQUARE`, `ELLIPSE`, `ROUNDED_RECTANGLE`, `DIAMOND`, the four triangles, `HEXAGON`,
`OCTAGON`, `PENTAGON`, `STAR`, `TRAPEZOID`, `MANUAL_INPUT`, `DOCUMENT_SINGLE`, `SHIELD`, `SPEECH_BUBBLE`,
`CHEVRON`, ...), plus `STICKY` and `TEXT`. Colours: the FigJam palette by name (`light-yellow`, `violet`, ...;
the full list is `PALETTE` in `flows.py`). Imported shapes keep their FigJam node ids; shapes drawn on the atlas get
`n` + a short random id. `python3 Tools/Build/froglet_atlas/flows.py check` checks every chart and `concepts.yaml`.

## Chart concepts

`flows/concepts.yaml`, one entry per idea: `id`, `name`, `match` (a case-insensitive regex over a shape's text),
`flows`/`skip` (charts it is or is not read on), `is` (what the chart says), `about` (atlas ids: `L:` loops, `V:`,
`E:`...), `drivers` (the loop model's drivers), `now` (built | part | changed | absent | dropped), `game` (what the
game has today, with evidence), `insight` (what joining the chart to the model shows), `answers` (a loop whose open
gap it may answer: a lead, never applied by itself). `checked` is the date the standings were last read against the
game. When a chart and Current disagree, Current wins; where Current is silent, the chart is guidance.

## Importing another FigJam board

`Tools/Build/froglet_atlas/import_figjam.py` turns the Figma connector's `get_figjam` output (saved under
`views-in/figjam/<key>.txt`) and a screenshot of the board (for the colours the connector leaves out) into a chart:

```
python3 Tools/Build/froglet_atlas/import_figjam.py views-in/figjam/<key>.txt --png board.png --slug <slug> \
  --name "<board name>" --key <key> --first <first activity> --last <last activity>
```

`--origin x,y --scale s` place the screenshot when its bounds differ from the board's. Then add the chart's
`status` (age, standing, use), its `stages` if it draws a roadmap, and concepts for what it says.

Boards: `python3 Tools/Build/froglet_atlas/flows.py list`. Not imported: the Audio workflow board
(`9I8G7JAMkhCtEQ6pcQoQ6I`): the Figma account the connector uses has no access to it ("could not access the requested
file", 2026-12-11, not a rate limit). Someone with access shares it with that account, or exports its contents.
