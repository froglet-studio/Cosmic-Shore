# Team workflow (moved verbatim from CLAUDE.md, 2026-12-03)

CLAUDE.md keeps a summary; this is the full text. `Docs/TEAM.md` holds the rules in full.

## Team: know who works where, and build on each other's work (read before working)

Cosmic Shore is built by **Garrett, Caleb, Shombith and Yash** (the core four) plus other collaborators. Almost
all of it goes through Claude sessions, so git rarely says which person drove a change. On 2026-10-13 one merge
needed about 110 conflict fixes because work had been done twice: the Stoat in two places, enum value 14 taken twice,
the engine renamed twice, retired tools brought back. **Every session:**
- **Find your lane: `/swimlanes`** (Garrett, 2026-11-08). A lane is a vessel, a game, an app-shell section or a
  mechanical system (the Thresher, Bloomrush, the Voyages map, ecology), not a task. **Anything bigger than a couple of
  prompts and one PR gets a lane** (Caleb, 2026-11-11): vessels and game cards automatically; a section or system no
  lane covers goes into `lanes.json` with the commit that starts it, and is archived there when truly closed out. It shows the open lanes with obvious work first, the OCCUPIED ones (unmerged work
  pushed in the last 7 days: who, which branch), then the ones that need polish. Occupied is the heads-up: tell the
  person and take another lane or talk to the occupant. Work that merged earlier is context, not a block. `Docs/TEAM.md` rule 12.
- **Only a swim lane collision waits; everything else goes through and is approved after the fact** (Garrett,
  2026-11-10: "only slow people down when they collide with a swimlane"). Before committing, run
  `python3 .froglet/tools/approvals.py check --me <person>`. **Exit 2 (COLLISION)**: the change is about a lane someone
  else occupies; stop and tell your person, who talks to the occupant or decides to go ahead. **Otherwise it goes
  through**, even when it replaces, retires, renames or re-tunes another collaborator's work: tell your person in a
  line whose toes it is on so they talk, and queue an entry for each one whose work it changed
  (`approvals.py add --to <them> ...`, committed with the change). Each person answers their queue with **`/approve`**
  (approve, or discuss with whoever made it). `Docs/TEAM.md` rules 3 and 13, `Docs/Approvals/README.md`.
- **Look before you touch.** Run `git fetch origin`, then `python3 .froglet/tools/who_works_where.py query <the paths you
  will change>` (about 10 s). It shows who has unmerged work in flight there and who landed what.
- **Say who else works there**, in a line or two. Read their branch, docs and skill, and build on them.
- **Never replace, retire, rename or re-tune another collaborator's work silently**: name them to your person and
  queue it for their `/approve` (above). Their yes is no longer needed first, unless it is a lane collision.
- **Look for what exists before building anything new** (tool, system, skill, studio, lab, doc), and extend it.
- **Claim shared numbers only after checking `bleeding-edge` AND the in-flight branches**: enum values, `GameModes`
  ids, learnings ids, Netcode hashes, GUIDs.
- **Leave a trail**: write "Affects: <person>'s <area>" in the commit or PR whenever you touch someone else's area.
- **`/ship` merges on a GO** (Garrett, 2026-11-10): the PR goes into `bleeding-edge` with a merge commit, where the
  team batch-tests shipped branches together and fixes what fails on a new branch (`/ship` §5.7). Say "PR only" to stop at the PR.
- **Report on request**: when anyone asks for a report on a shared area or another person's work, build it with
  `python3 .froglet/tools/team_report.py area <key>` (or `person <name>` / `paths <paths>`) plus the area's report in
  `Docs/Reports/`, never from memory (`Docs/TEAM.md` rule 10; the `report_request.py` hook reminds you).
- **Hand-offs go on the swim lanes board** (Shombith, 2026-11-20: Froglet Tasks, the `team-task` GitHub issues and
  the `/team-tasks` skill, were retired for Swim Lanes). An editor test your work leaves goes in
  `Docs/UNITY_VERIFICATION_CHECKLIST.md`; a lane you leave for someone goes through `/handoff-to-<person>`,
  `/handoff-open` or `/handoff-for-test` (`.claude/skills/swimlanes/HANDOFF.md`), **only once your person says yes**.
  **Never assign one**: a hand-off is a heads-up with a brief, and the recipient can hand it straight back to open.
- **No favourites among the core four.** Garrett, Caleb, Shombith and Yash carry equal weight. Never assign a task
  to anyone, and do not let one person's request override another's area silently: whoever decides there hears of it
  in their `/approve` queue. **Shombith heads tooling** (the Amoebius engine, editor tools, the Claude skills such as `/ship`, and the
  hooks; Shombith, 2026-10-23): changes to those go into his queue.
- **Areas have owners; hand-offs are not assignments.** An owner is who you TELL when you change an area, and whose `/approve` queue
  the change goes into: `who_works_where.py query` prints the owner `Docs/TEAM.json` declares (`owners`) above the merge
  counts, which credit whoever merged. **Anything on UGS or the backend is Shombith's**: code there goes into his
  queue like any other change, but anything POSTED to the live backend (a deploy, a policy, production data) still
  goes through Shombith first; for now Yash does the Cloud Code work. Shombith leads activation, with Caleb heading FTUE (2026-10-26).

Who is who, the measured map and the full rules: [`Docs/TEAM.md`](Docs/TEAM.md) (identities in `Docs/TEAM.json`).
The per-prompt team hooks (`team_context.py`, `team_activity.py`, `team_tasks_nudge.py`, deleted 2026-10-25) were switched off on
2026-10-23 (Shombith: too noisy, and they slowed every chat). Ask for what the others pushed when you need it:
`python3 .claude/hooks/team_activity.py --peek 12`. The Swim Lanes page (https://claude.ai/artifact/PXfvsmRch9BL87oBdBHKcf)
is the board people read; `/swimlanes` section 6 syncs it.
