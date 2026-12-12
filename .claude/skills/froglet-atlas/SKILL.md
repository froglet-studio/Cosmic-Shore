---
name: froglet-atlas
description: Add to the Froglet Atlas (the studio's hub page, https://claude.ai/artifact/8XkvFKuTFeEpRoLfp8QQpw) - a new view, a lens, an activity source (Notion, analytics, any service), a workbench that edits a thing and sends the work off, a tool or skill made findable from the atlas, or a new term - using the atlas's glossary words and passing its checks. Use on "/froglet-atlas", "add a view / tab to the atlas", "show <X> in the atlas", "a lens for <measure>", "colour the atlas by <X>", "a workbench for <thing>", "make <thing> editable from the atlas", "put my tool in the atlas", "what does <atlas word> mean", "the atlas glossary / terminology", or before changing froglet-tools' atlas/ (froglet_atlas, VIEWS.md, glossary.yaml, page/, web/). For moving loops and ideas through the layers, the steward run and republishing, use /loop-atlas.
---
<!-- Shared from froglet-studio/froglet-tools (.claude/skills/froglet-atlas). Edit it there: tools/froglet_sync.py overwrites this copy. In a game other than Cosmic Shore, read .froglet/RULES.md section 3 first: this game's trunk, checks and team come from .froglet/game.json. -->


# Froglet Atlas: add a view, lens, workbench, tool or term

The atlas lives in **froglet-studio/froglet-tools** under `atlas/` (shared by every game; this skill is synced into each
game repo from there). It reads each game from that game's checkout, found by `games.yaml` (beside froglet-tools, or
`FROGLET_<GAME>_DIR`). A path written `atlas/...` is a froglet-tools file; any other path (`Docs/...`, `Assets/...`)
is a file of the game. Work on the atlas itself happens in froglet-tools; a game's own model (its loops, fleet,
canon, lore) is changed in the game's repo. If you are in a game repo and need to change the atlas, clone
froglet-tools beside it (`git clone https://github.com/froglet-studio/froglet-tools ../froglet-tools`).

The atlas is one page with many **views** (tabs), each a tree of **nodes** you **zoom** into; a node that holds others is
a **container**; the **card** describes the selected node; a **lens** colours or sizes every node by a measure; the
**layer** menu shows Current, Planned or Proposed; a **workbench** is a page where you change one kind of thing and
send it through **propose**, **plan** and **enact**. Every word is defined in `atlas/GLOSSARY.md`
(generated from `atlas/glossary.yaml`). Use those words in page labels, docs, commits, PR bodies and prompts.

## 1. Start

1. Read `atlas/CONTRIBUTING.md` (the guide) and the part of `atlas/VIEWS.md` (the contract) it
   points to for what you are adding.
2. Check who else is on it: open pull requests in froglet-tools that touch `atlas/` (and, for game data, the game's
   own PRs; in Cosmic Shore `/swimlanes`, lane `loop-atlas`, owner Garrett). Other sessions often work on the atlas at the same time: name the files you will touch
   in your PR, and if another open PR edits the same page template, build on its branch or tell your person.
3. `python3 atlas/froglet_atlas list` (in froglet-tools) shows the views and lenses that exist. Extend one before adding another.

## 2. Build it

Follow the matching section of `CONTRIBUTING.md`:

| Adding | Section | Copy from |
| --- | --- | --- |
| a view | Add a view | `atlas/froglet_atlas/views/terms.py` (small), `views/tools.py` (groups, relations) |
| a lens | Add a lens | `m=` on records, or `View.lens_add` in `views/people.py` |
| an activity source | Add an activity source | `fetch_notion.py` + `views-in/notion/` |
| a workbench | Add a workbench | the Vessel workbench (Cosmic Shore's own: `Docs/LoopAtlas/page/vessels.template.html`, `Tools/Build/vessel_rework.py`, `Docs/LoopAtlas/model/rework.yaml` in the game) |
| a tool or skill | Add a tool or skill | the Tools view reads docstrings and SKILL.md descriptions |
| a word | Add a term | `glossary.yaml` |

Rules that hold for every addition:
- Reuse canonical ids (`VIEWS.md` section 2) so your nodes join the ones other views show. A new prefix goes in that
  table in the same PR.
- A group is named by what it holds, never by an alphabetical range. A quantity people compare by size (time, lines,
  players) is offered as a size, not only a colour.
- A workbench writes only `requests` and `decisions` in the shapes `PROCESS.md` lists; it never adds database rules,
  and `plan`, `enact` and `done` are a person's decisions, never Claude's.
- Generators read through `ctx` and write nothing; outside data comes only from a committed snapshot.

## 3. Check it

```
python3 atlas/froglet_atlas self-test
python3 atlas/froglet_atlas check          # views valid, GLOSSARY.md current, phrase warnings
python3 atlas/froglet_atlas terms          # fix every phrase it flags in files you touched
python3 atlas/froglet_atlas build --html <scratch>/fa
```

Open `<scratch>/fa/index.html` (with `/artifact-emulator` or a headless browser; `window.__fa.open(view, id)` jumps to
a node) and look at what you added as a newcomer would: can they tell what each container holds and what each
button does? A change to a game's loop model is made in the game's repo and also needs its `python3 Tools/Build/loop_atlas.py --check`.

## 4. Ship it

1. Commit with the glossary's words (`feat(froglet-atlas): <view|lens|workbench> <name>`), one PR against
   froglet-tools `main` (and, when the game's data changes too, one in the game repo; link the two). Name in the PR which page templates and views you touched.
2. Add your view to `VIEWS.md` section 9, a new workbench to `CONTRIBUTING.md`'s list in "Add a workbench" if it is a
   new pattern, and any new word to `glossary.yaml` (then `terms --write`).
3. After it merges, republish the atlas with `/loop-atlas` section 6 (`index.html`, `loops.html`, every workbench page,
   `views/**`). Never publish a second atlas.
