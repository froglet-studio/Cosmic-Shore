# Tasks on the Froglet Atlas: project management, moved from Notion

Garrett, 2026-12-11: "we are moving from notion to the froglet atlas. we need tools so that jake can use the froglet
atlas and stop updating notion. the tasks pulled from notion need to be interfaced so we can do project management in
the atlas."

The words here (task, jog, calls inbox, the atlas database, steward run) are defined in `GLOSSARY.md`.

## Where task data lives

| What | Where | Who writes it |
| --- | --- | --- |
| **The live tasks** (the source of truth from 2026-12-11) | The atlas database: `tasks/<id>` (one document per task, written whole, with its history), `taskcomments`, `calls` (a team call's notes and the mark on every line), `triage` (an imported call line handled), `taskmeta/jogs` (the jogs and which is current) | Everyone on the roster, from the Tasks page, in real time |
| **The committed copy** | `Docs/LoopAtlas/views-in/tasks/tasks.json`: the Notion import, with every database change folded in | `Tools/Build/froglet_atlas/fetch_tasks.py --from-db`, run by the daily steward run; history, CI, the `tasks` view and Claude sessions read it |
| **Notion** | The Jog Builds Table 2026, the Notes staging area, the Swimlanes database | Nobody. A frozen archive from the import (every task links to its Notion page). Turning Notion off is Garrett's call |

Why the database and not YAML in the repo: a task changes many times a day, by people who do not open pull requests
(Jake, the Froglets). The database is live for everyone at once and records who changed what; the repo still gets a
daily copy, so nothing is lost and every session can read the task list. When the atlas moves to the website
(ACCESS.md, "Website"), these collections move with it: the Worker's rules for them are already in
`web/atlas-rules.js`.

## The Tasks page (tasks.html)

Open it from the atlas header (**Tasks**), from any task's card (**Open on the Tasks page**), or at `tasks.html` beside
the map. What Notion did, and where it is now:

| In Notion | On the Tasks page |
| --- | --- |
| Jog Builds Table 2026 (table) | **List**: sortable, status changes in the row |
| A person's board (Caleb's Dashboard of Dashboards: Garrett's, Shombith's, Yash's... tasks) | **Board** with the person filter ("My tasks", anyone), or **People**: everyone's open work, most urgent first |
| Board grouped by Status | **Board**: drag a card to another status |
| Milestone (Q1 J1 ... Q4J4, Sprint, Froglet, Vlater) | **Jogs**: every jog with its progress; plan a jog (Plan role), start the next one, set the current one |
| A task page (properties, body, comments) | The task card: every field, notes, comments, history (who changed what), what in the game it is about (atlas ids), the call it came from, its Notion page, **Start in Claude** |
| Notes staging area (Jake's call notes, colour key) | **Calls inbox** |

The fields and words are the Jog Builds Table's own (statuses Known, Open, In Frogress, Paused, Test, Done, Closed;
priorities 0 - Critical, 1 - High, 2 - Low; the same categories and types), so nobody relearns them. Tasks the page
adds are numbered on from the last Notion ID.

Tasks link to the atlas: a task names the vessels, game modes and loops it is about (found by name at import; add
more on the card as `V:Squirrel`, `L:arcade`, `GM:Regatta`). They show on those nodes' cards in every view, and the
`open-tasks` lens colours each thing by its open tasks.

## Jake's work: the Calls inbox

Jake turned each team call's notes (the NotesBot summary) into tasks: he pasted the notes into Notion, coloured every
line (red Ignore, green Send to Garrett/Caleb, blue Make task, orange Update document, purple Addressed) and typed the
blue ones into the Jog Builds Table with who they were for. The Calls inbox does the same in one place:

1. **New call**: paste the notes; the date, title and speakers are filled in. Each line becomes a row.
2. **Mark each line** with the same five marks (buttons, or keys 1-5 on the focused line, J and K to move).
   **Suggest marks** asks Claude for a first pass; nothing is marked until you press a mark.
3. **Draft tasks with Claude**: Claude reads the lines marked Make task and drafts one task each, with who it is for,
   priority, category and the atlas things it is about. Edit, then **Make task** (or **Make all**). Without Claude,
   **Draft them by hand**.
4. **Still to act on** lists every line marked Send, Make task or Update document that nobody has handled, from the
   calls added here and from Notion's notes (617 lines at the import). Garrett and Caleb read the Send list there and
   mark lines Addressed.

Claude runs as the viewer's own Claude (the page's `sample` capability, with their consent), one request per click.

## Roles

`model/access.yaml` steps: `task` (add, edit, assign, change status, comment) and `triage` (the Calls inbox) need
Propose; `jog` (move tasks into or out of a jog, set Critical, start a jog) and `task-delete` need Plan. Jake is on the
roster with Propose. On claude.ai the page only shows what a role allows (ACCESS.md); on the website the Worker
enforces it.

A person whose atlas id is not in `access.yaml` yet is matched by first name and counts as Propose at most: Jake can
work from day one if his claude.ai name starts with "Jake". Fill his `claude` id in (the page's header and every
refusal show "your atlas id") to make it exact.

## The import and the daily fold

- Import (once, 2026-12-11): `fetch_tasks.py --notion <dump dir>` from the Notion connector (the Jog Builds Table as
  one SQL `json_group_array`, the Notes staging area page, the Swimlanes database). 1,256 tasks, 73 calls, 617 call
  lines still to act on, 37 swim lanes. People are first names; anyone the import could not name is "Notion guest
  <4 hex>" (rename them in `PEOPLE` in `fetch_tasks.py`). No emails or Notion user ids are kept.
- Daily: the steward run exports `tasks`, `taskcomments`, `calls`, `triage` with `db_list` into
  `<scratch>/db/<collection>/<id>.json` (the export `gather` already reads) and runs `fetch_tasks.py --from-db
  <scratch>/db`, then commits `views-in/tasks/tasks.json` with its other changes.
- Check: `fetch_tasks.py --check` (no unknown status, no email, no Notion user id).
