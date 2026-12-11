# Google Drive snapshot (views-in/drive)

What the Froglet Atlas `drive` view reads (`Tools/Build/froglet_atlas/views/drive.py`). The build reads only this
file, so it runs offline and in CI. **Metadata only: no file contents.**

| File | Holds |
| --- | --- |
| `files.json` | `drives`: every shared drive (plus `mydrive`, Garrett's Froglet files, and `shared`, Froglet files shared with him) with its file and folder counts, bytes, first and last dates, files per person and per month, and what kinds it holds. `items`: every folder, Google Doc/Sheet/Slides, PDF, Office file, design source (blend, fbx, psd, ...), build and archive: id, drive, parent folder, title, kind, created, modified, who last changed it, size, link, and `auto` (atlas ids named in its title). Pictures, sound, video and binaries are tallied on their folder (`media`). |

**How and when.** 2026-12-11, by a Claude session with the Google Drive connector: `search_files` with
`'<shared drive id>' in ancestors` per drive (1,000 a page), and Google Docs/Sheets/Slides/PDFs owned by or shared with
Garrett, saved as JSON pages plus `drives.json`, then
`python3 Tools/Build/froglet_atlas/fetch_drive.py --from-dump <crawl folder>`. About 5,300 files seen.

**Partial drives.** `.apk Sandbox` and the older `Audio/Video` drive have more than 1,000 files; past the first page only
their folders, documents and builds were crawled, so their counts are lower bounds (`partial` in the file). The
`Collective` drive returned nothing to this account.

**Refresh.** Run a new connector crawl the same way and `--from-dump` it (commit `files.json`). The connector has no
API token path yet; a service account with Drive read access could be added to the fetcher later.

**Privacy.** No email addresses and no Drive user ids. People are reduced to the names in `Docs/TEAM.json`; everyone
else is `others` (so earlier collaborators show as `others`). The Administration drive is totals only. Pitch and
investor documents count as private (they name the people Froglet pitched; the map has outside guests). Any file whose
title or folder reads as personal, legal, financial or a credential shows as "Private document" with no link.
Shared-with-me files owned outside Froglet are dropped unless they name a Froglet project. The fetcher refuses to
write a file that holds an email address.
