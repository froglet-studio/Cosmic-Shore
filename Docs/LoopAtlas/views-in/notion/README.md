# Notion snapshot (views-in/notion)

What the Froglet Atlas `notion` view reads (`Tools/Build/froglet_atlas/views/notion.py`). The build reads only these
files, so it runs offline and in CI.

| File | Holds |
| --- | --- |
| `pages.json` | Every Notion page and database the crawl saw: id, title, url, breadcrumb, last edit, its database when it is a row, a one-line summary when someone wrote one, topics, `links` (atlas ids it is about, linked by hand) and `auto` (found by name: a vessel, game mode or loop named in the title or breadcrumb). |
| `databases.json` | The databases: fields, rows, the dates they span, and rows by status, by person and by month opened. |

**How and when.** 2026-12-05, by a Claude session using the Notion connector (search per teamspace and per atlas name,
fetch for the summaries, query for the trackers' counts), turned into these files by
`python3 Tools/Build/froglet_atlas/fetch_notion.py --from-dump <crawl folder>`. The `fetched` field in each file has
the time. Notion's shared query quota ran out during the crawl, so a few small databases were counted from saved views.

**Refresh.** `NOTION_TOKEN=<integration secret> python3 Tools/Build/froglet_atlas/fetch_notion.py --api` crawls every
page an integration can see (share the teamspaces with it first) and writes the same two files. Or run a new connector
crawl and `--from-dump` it. Commit both files together.

**Privacy.** No email addresses and no Notion user ids. People in the counts are reduced to the names in
`Docs/TEAM.json`; everyone else is counted under `others`. Summaries of pages under bios or personnel are dropped.
The script refuses to write a file that holds an email address.
