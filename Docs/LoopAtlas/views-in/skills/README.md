# views-in/skills

`usage.json`: how much each Claude skill (`.claude/skills/`) and build tool (`Tools/Build/`) is used, for the Tools
view's usage groups, the "Most used" card and the lenses "Uses (PRs naming it)" and "Last used".

Written by `python3 Tools/Build/froglet_atlas/fetch_skill_usage.py` (the module docstring says exactly what each count
is). It reads the pull requests opened in the last 90 days through `gh api` (REST) and the last 90 days of
`bleeding-edge` (fetched with `--depth=4000 --filter=blob:none`), plus `.claude/skills/froglet-skills/froglet_skills.py`
for when each skill was created and the PR that landed it.

Nothing in the repo logs a skill being run, so a use is a PR or commit that names `/<skill>`, a path in the skill's
folder, or one of the skill's scripts by file name (`gates.sh` counts for `/ship`). A skill run without leaving a trace
(a look-up, a hand-off) reads as unused; a PR that only mentions a skill counts as a use.

Kept: skill and tool names, counts, dates, PR numbers and first names from Docs/TEAM.json or a PR's "Requested by" line.
No PR text, emails or logins. First snapshot: 2026-12-11 (1,454 PRs, 6,021 commits).
