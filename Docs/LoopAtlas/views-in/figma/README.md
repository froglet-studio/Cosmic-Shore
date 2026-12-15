# Figma snapshot (views-in/figma)

What the Froglet Atlas `figma` view reads (`Tools/Build/froglet_atlas/views/figma.py`). The build reads only this
file, so it runs offline and in CI.

| File | Holds |
| --- | --- |
| `files.json` | `files`: every Figma design file and FigJam board the crawl could open: key, title, url, team, pages, first and last activity, comment counts by person, `by_month`, and `history` (dated events: comments, saved versions, Figma notification e-mails, Notion pages that link the file), plus `auto` (atlas ids found by name in the title, pages and comments). `named_only`: files seen only in an invite or access e-mail, with the date. |

**How and when.** 2026-12-11, by a Claude session using the Figma connector. The connector cannot list a team's
files and has no version history, so the file keys came from Figma links in Notion pages and from Figma's comment
notification e-mails (whose sender carries the file key). Each file was read with `get_metadata` (pages; design
files only) and `get_comments` (the 50 newest root comments at most, marked `partial` when there were more).
Turned into this file by `python3 Tools/Build/froglet_atlas/fetch_figma.py --from-dump <crawl folder>`.

**Refresh, complete.** With a read-only Figma personal access token (scopes `file_content:read`,
`file_versions:read`, `projects:read`, `file_comments:read`) in `FIGMA_TOKEN` and `api.figma.com` allowed:
`python3 Tools/Build/froglet_atlas/fetch_figma.py --api --team 1020769194444025341` lists every project and file of
the Froglet Studio team, with every saved version and every comment. It merges with what is here, so the e-mail and
Notion events stay. Add `--file <key>` for a file outside the team.

**Privacy.** No e-mail addresses, Figma user ids, avatars or signed attachment links (the script refuses to write
them). People are reduced to the names in `Docs/TEAM.json`; everyone else is counted under `others`, and their names
are replaced with "someone" in comment text and file titles. Comment text is cut at 160 characters.
