<!-- Shared from froglet-studio/froglet-tools (shared/RULES.md). Edit it there: tools/froglet_sync.py overwrites this copy. -->
# Froglet rules for every repo

Shared by every Froglet repository from froglet-studio/froglet-tools (`shared/RULES.md`). A game repo gets this file as
`.froglet/RULES.md` and its CLAUDE.md imports it, so every session in every repo starts with these. Edit them in
froglet-tools only; the sync (`tools/froglet_sync.py`) carries the change to the games.

## 1. Make it easy on the person, without being asked

Garrett, 2026-12-12: "make it easy. do what you can and i will do what is left. remember that it is always better if
you make it easy on me", and "i'm trying to train you to do that proactively so i can save both the time asking for it
and the time that it saves me that you made it easy". He made it "a high level rule" "that everything should benefit
from".

- Do everything you can yourself first. Only what truly needs a person goes back to them: a click only their account
  can make, a secret only they hold, a decision that is theirs.
- Hand that back as the fewest, smallest steps, in one short list, each ready to act on: the exact link (prefilled
  where the site allows, such as `https://github.com/new?owner=...&name=...`), the exact name, value or command to
  paste, and what they will see when it worked.
- Never make them ask for this. Don't leave a step as "set up X" or "configure Y"; spell it out, or do it.
- Say what you will do the moment their step is done, then do it without waiting to be asked again.
- When work suits a teammate better (Shombith for hosting and Cloudflare, for example), write the hand-off so they
  can finish it the same way: every step ready, nothing to look up.

## 2. Where shared things live

- Anything two or more games use (the Froglet Atlas, studio-wide tools, skills, these rules) lives in
  froglet-studio/froglet-tools. A game repo holds only what is that game's own.
- A skill or tool that a second game needs moves to froglet-tools (`/share-tool`), instead of being copied.
- Never edit a shared file inside a game repo: it is overwritten by the next sync. Each one says so at its top.

## 3. Shared skills and tools in each game

The shared skills (`/ship`, `/reorient`, `/trunk-doctor`, `/refactor`, `/pareto-search` and the rest in
froglet-tools' `shared/sync.yaml`) were written in Cosmic Shore and keep its examples. Each game's own facts come from
its `.froglet/game.json` (print them with `python3 .froglet/tools/froglet_game.py`):

- Where a shared skill says `bleeding-edge`, use the game's `trunk` (Cosmic Shore and Tumult: `bleeding-edge`,
  Slipstream: `main`). `Docs/TEAM.json` and `Docs/TEAM.md` are the game's `team` and `team_map`.
- A step that names a Cosmic Shore tool or engine (`Tools/Build/...`, Unity, a vessel, the Fleet Codex) is that
  game's version of the step. In another game do what `.froglet/game.json` names for it (`ship.triage`,
  `ship.gates`, `checks`), or skip the step and say so in one line. Never report a check that did not run.
- Every game has the shared tools in `.froglet/tools/`: `froglet_game.py`, `who_works_where.py`, `team_report.py`,
  `check_claude_md_size.py`, `check_large_files.py`, `approvals.py`, `handoff.py`, `risky_merge.py` and
  `pareto_complexity.py` (the Pareto search engine). A game's own data stays in the game: its swim lanes in
  `.froglet/lanes.json`, its approvals in `Docs/Approvals/`, its handoffs in `Docs/Handoffs/` (and the
  `/handoff-to-<person>` skills `handoff.py skills` writes from its team file).
- A lesson a shared skill learns in one game goes into froglet-tools, so every game gets it with the next sync.
