# views-in/history

The committed history snapshot: what the People and Time views, and every "Worked on" (on a person) and "Who worked
on it" (on a game, vessel, loop, system) list, are built from on a clone that holds no git history: a shallow clone,
CI, a `git archive`, the froglet.games port. A full clone with the PR cache builds them live instead
(`Tools/Build/froglet_atlas/views/_history.py` says the order).

Written by `python3 Tools/Build/froglet_atlas fetch-history` on a full clone (`Tools/Build/froglet_atlas/history_snapshot.py`;
it fetches every pull request with `Tools/Build/history_atlas_github.py`, then runs `Tools/Build/history_atlas.py`'s
build in memory and keeps a compact summary). The daily steward (`/loop-atlas`) refreshes it.

- `history.json`: every person (hours, commits, months, kinds of work, swim lanes, loops, folders, reviews given,
  rhythm), every pull request (number, title, author, state, dates, size, reviewers, swim lanes; as columns), the swim
  lanes, loops, owned areas, kinds of work, and the months, ISO weeks and days.
- `lenses.json`: the folder lenses (effort, attended, agent, review, commits, first and last touched, contributors,
  bus factor, top contributor, last touched by) as columns over one folder list, and per file the effort hours split
  by person (top 5; a `.meta` file's hours count for its asset).
- `recent.json`: the commits of the last 14 days with their files (the Time view's commit cards) and the 90-day
  recent-effort lens.

Kept: names the map already shows (Docs/TEAM.json names, else a GitHub handle), counts, hours, dates, PR numbers,
titles and branch names. No emails, PR bodies or logins table. Hours are estimates (Docs/LoopAtlas/HISTORY.md).
