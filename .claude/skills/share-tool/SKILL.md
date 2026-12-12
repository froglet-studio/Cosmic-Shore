---
name: share-tool
description: Move a skill, tool or rule that more than one Froglet game needs into froglet-studio/froglet-tools, so every game repo gets the same one through the sync, instead of copying it. Use on "/share-tool", "make this skill shared", "use this in Tumult / Slipstream / Before the Sky too", "move this tool to the tools repo", or when you are about to copy a skill or script from one game repo into another.
---
<!-- Shared from froglet-studio/froglet-tools (.claude/skills/share-tool). Edit it there: tools/froglet_sync.py overwrites this copy. In a game other than Cosmic Shore, read .froglet/RULES.md section 3 first: this game's trunk, checks and team come from .froglet/game.json. -->


# Share a skill, tool or rule across the Froglet games

froglet-studio/froglet-tools holds everything two or more games use: the Froglet Atlas (`atlas/`), shared skills
(`.claude/skills/`), shared tools (`tools/`) and the rules every repo starts with (`shared/RULES.md`). Each game repo
receives the shared skills and rules by sync (`tools/froglet_sync.py`), so nobody copies them by hand. Read
`shared/RULES.md` first; rule 1 (make it easy on the person) applies to this work too.

## 1. Decide it is shared

Share it when a second game needs it, or when it never was about one game (a studio process, the atlas, people).
Keep it in the game when it reads that game's engine files (Unity assets, the game's scenes) and nothing else would
use it. If only part is general, share that part and leave a thin game-side wrapper.

## 2. Move it

1. In froglet-tools, on a branch: put a skill in `.claude/skills/<name>/`, a script in `tools/` (or `atlas/tools/` if
   it feeds the atlas). Keep its name, so `/name` keeps working everywhere.
2. Make every path it names say where it lives: `atlas/...` or `tools/...` for froglet-tools, a game path only for a
   game's file, and say which game. A tool that reads a game finds it with `games.yaml` (`import froglet_atlas as
   fa; fa.GAMES`), never with a hard-coded `../Cosmic-Shore`.
3. Add it to `shared/sync.yaml` (`skills:` or `files:`) so the games receive it.
4. `python3 tools/froglet_sync.py check` and the repo's own checks (`.github/workflows/`), then open the PR.
5. In the game repo it came from, a second PR deletes the old copy (the sync then puts the shared one back under the
   same name, marked shared). Link the two PRs.

## 3. After it merges

The sync workflow (`sync-games.yml`) opens a PR in every game repo with the new shared files. Tell the person which
PRs to merge, as a short list of links, per rule 1.
