# The History Atlas: who did what, and how much time went where

Garrett, 2026-12-05: "I want a contributor atlas that can show who did what. I want a time atlas that can show how
much effort has been put into each aspect."

The History Atlas reads the whole git history of Cosmic Shore (every commit since April 2022) and every pull request
with its reviews, credits each change to the person who drove it, estimates the effort behind it, and places it on
every lens the studio uses: the folder tree, the kind of work, the swim lanes, the Loop Atlas loops and the owned
areas. It feeds three things:

| Output | What it is | Where |
| --- | --- | --- |
| **People view** | Contributors > where their hours went (kinds, lanes, loops, folders), year by year, their PRs, the reviews they gave | `froglet-tools atlas/froglet_atlas/views/people.py` |
| **Time view** | Years > months > ISO weeks > days > each commit; and effort by aspect (kind, lane, loop, area) through the years | `froglet-tools atlas/froglet_atlas/views/time.py` |
| **Lenses** | Numbers keyed by Code Atlas ids (`f:`/`d:`) and by `lane:`, `L:`, `area:`, `P:`, so any Froglet Atlas view can be coloured by them (VIEWS.md section 7) | written by the two views |
| **History explorer** | A page that slices the same tables live: zoom any lens, filter by person, mode and dates, a who-by-where matrix | `Docs/LoopAtlas/page/history.html`, published at https://claude.ai/artifact/1CvE4jSHj3fmPBu3MaJXgK |

## Run it

```bash
python3 Tools/Build/history_atlas_github.py fetch      # every PR, its reviews and comment counts (gh or GITHUB_TOKEN); incremental
python3 Tools/Build/history_atlas.py build             # needs full history: a clone with --filter=blob:limit=300k is enough
python3 Tools/Build/history_atlas.py report            # the studio summary
python3 Tools/Build/history_atlas.py person Yash       # one person
python3 Tools/Build/history_atlas.py path Assets/_Scripts/Controller/Vessel
python3 Tools/Build/history_atlas.py page /tmp/history # the explorer page and its data, ready to publish
python3 ../froglet-tools/atlas/froglet_atlas build --only people,time
```

A shallow clone (the default here) holds no history: fetch it first, e.g. `git clone --filter=blob:limit=300k
--single-branch --branch bleeding-edge <url>` (about 450 MB; big binaries are left out and count as binary changes)
and pass `--git-dir` to that clone. Everything it writes is ignored by git: `history-cache/` (the PR cache and the
line counts, so a rebuild takes about a minute) and `history-out/` (`history.json`, `lenses.json`, `facts.json`).
The nightly `history-atlas.yml` workflow builds it and keeps the output as a workflow artifact.

**The committed snapshot.** So the People and Time views, and every "Worked on" and "Who worked on it" list, build on
a shallow clone, in CI and on the froglet.games port, `python3 ../froglet-tools/atlas/froglet_atlas fetch-history` (on a full
clone; fetches the PRs, then builds in memory) writes a compact summary of the same build to
`Docs/LoopAtlas/views-in/history/` (under 2 MB, committed; the daily steward refreshes it). It keeps every person,
pull request, swim lane, loop, area and month / week / day, the folder lenses, per-file effort split by person, and
the commit cards of the last 14 days. The atlas reads, in order: `history-out/`, a live build when the clone is full
and holds the PR cache, the snapshot, a live build without PRs (`views/_history.py`).

## Who: one person and one mode per commit

Most commits are written by Claude, so a commit's git author rarely names the person who drove it. Each commit is
credited by the first rule that answers:

| Mode | Rule | Credited to |
| --- | --- | --- |
| **own** | a person's commit with no Claude co-author | its author |
| **paired** | a person's commit with `Co-Authored-By: Claude`, or a Claude commit committed under a person's identity (a session on their machine) | its author or committer |
| **agent** | a Claude commit made in the cloud | the pull request that landed it: "Requested by" in its body, else its GitHub author, else whoever merged it, else the owner of its branch prefix (`Docs/TEAM.json`); without a PR, the person the other commits of the same Claude session name, else the person whose merge took it in, else the person who merged the mainline merge that carried it |
| merge | a merge commit | its author; merges carry no file changes of their own |

Identities merge by `Docs/TEAM.json` names and emails, then by shared emails and names. A GitHub login maps to a
person through a TEAM.json noreply email, through the person's own commits inside that login's PRs, or else becomes
a person of its own. A commit carried by a stack of PRs belongs to the first PR that merged it.

Measured on 2026-12-05 (18,333 commits): credited by author 8,494, by PR author 7,290, by "Requested by" 1,138, by a
person's merge that absorbed it 438, by session 381, by carrier merge 136, by committer 11; **445 stay unattributed**
(Claude commits of March to October 2026 pushed between branches with no PR and no person's merge; about 2% of the
hours, shown as the person "unattributed").

**What it cannot see.** A person who steers a cloud session leaves no commit of their own: the session's commits are
credited to them, but the time they spent prompting, playing and judging is not in git. Testing in the editor,
design talk, Notion, Slack and the artifacts are not in git either. So attended hours are a floor for the people who
work mostly through Claude.

## How much: three estimates, never added into a timesheet

| Number | Method |
| --- | --- |
| **Attended hours** | Per person, every own and paired commit, review and merge they made, in time order. Events less than 2 h apart are one sitting; each event costs the gap since the previous one (capped at 2 h) and a sitting's first event costs 30 min (15 min when it is a review or merge). The "git-hours" method. |
| **Agent hours** | Per Claude session (the `Claude-Session` trailer, else person + PR), the same rule with a 1 h gap and 15 min for a first commit: wall-clock time a cloud session spent, credited to its person. Not a person's time. |
| **PR days** | Created to merged, per pull request: calendar time a change was open (on each PR record). |

A commit's hours are spread over the files it touched by weight `1 + log2(1 + lines changed)`; a `.meta` file weighs
0.2 and a binary 1. So a folder's hours are its share of the sittings spent on it, and folder totals add up. A
review's or merge's hours are spread over the files of its PR by the same weights. A commit touching more than 400
files is flagged a sweep (a re-bake, a rename, an import); its hours are still spread.

**Two numbers for a lane, loop or area.** Its own share (`h`) is the lower bound: a commit that touched the
Squirrel's files and shared flight or HUD code gives the Squirrel only the Squirrel files' slice. `touched` counts
every commit that touched it whole, the upper bound (shared work is then counted in every lane it touched, so
`touched` values do not add up). The Time view shows both, e.g. "Squirrel · 51-185 h"; the real effort lies between.

The knobs are constants at the top of `history_atlas.py` and are written into `history.json` (`method`), so every
build says which numbers made it.

**Lines** are a multiset line difference per file change (a moved line is no change) of the text the clone holds;
files the partial clone left out (binaries and anything over 300 KB) count 0 lines. Scenes, prefabs and assets are
YAML, so their lines are real but say little about effort: filter by kind.

## Where: the lenses every change is placed on

| Lens | From |
| --- | --- |
| Folder tree | the path (Code Atlas ids `f:<path>`, `d:<folder>`; lens values only for files alive at the build's head, folders include deleted files) |
| Kind of work | the path and extension: game code, tests, editor tools, build tools, docs, atlas, scenes, prefabs, data assets, materials, shaders, art, models, audio, UI layouts, engine (`Port/`), Claude skills, CI, settings, third-party |
| Swim lanes | `.claude/skills/swimlanes/lanes.json` through `swimlanes.py load_lanes` (vessels, games, app shell, systems); a file in several lanes splits its hours |
| Loops | the Code Atlas build's `code` links (`code_atlas.py build`, run first; without it only vessel names map to `L:vessel/<V>`); the root `L:era` is dropped when a more specific loop holds the file |
| Owned areas | `Docs/TEAM.json` `owners` paths (`area:<slug>`) and `Docs/Reports/areas.json` (`report:<key>`) |
| Time | `month:`, `week:` (a week belongs to the month of its Thursday), `day:` |

## The lenses the atlas gets

People view: `effort-hours` (by person), `commits` (by person), `contributors`, `bus-factor` (fewest people holding
half a path's hours), `top-contributor`, `last-touched-by`. Time view: `attended-hours`, `agent-hours`,
`review-hours`, `lines-changed`, `first-touched`, `last-touched`, `agent-share`, `recent-effort` (last 90 days, by
person). `effort-hours` and `commits` also carry `lane:`, `L:`, `area:` and `P:` ids, so loops, lanes and people are
coloured directly, not only through their code.

## The explorer page

`history.html` loads `history.json` and `facts.json.gz.txt` (the commit, file, touch and review tables, base64 gzip
because claude.ai serves no `.gz`) and does every aggregation in the browser, so any combination works:

- **Lens** picks the hierarchy you zoom through: Repository (folders), Kind > folders, Swim lanes (kind > lane >
  folders), Loops > folders, People > kind > folders, Owned areas > folders, Time (year > month > person > folders).
  Every lens ends in the folder tree, so you can always zoom down to one file.
- **Size** is hours, commits or lines; **colour** is top person, last active or agent share; the strip at each tile's
  foot is its split by person.
- **Modes** (own, paired, agent, review), **person** and a **date range** (drag across the weekly river) filter every
  number on the page.
- The card beside the map holds the zoomed node: effort, bus factor, who, how, kinds, its PRs and commits by hours,
  each linked to GitHub. **Who × where** is the person-by-child matrix of the current zoom; **People** is one card per
  contributor with their monthly effort.

To republish: `history_atlas.py page /tmp/history`, then publish the three files to the artifact.
