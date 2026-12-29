# Analytics snapshot (views-in/analytics)

What the Froglet Atlas `data` view reads for live numbers (`Tools/Build/froglet_atlas/views/data.py`). Without
`live.json` the view still shows every event, the loops each measures (`Docs/LoopAtlas/instrumentation.yaml` and
the loops' own `measure`) and the blind spots; the snapshot adds the numbers.

| File | Holds |
| --- | --- |
| `live.json` | Answers of the Froglet Analytics server's read routes for the last N days, release builds: the console pages (overview, retention, FTUE, economy, social, Toybox, data health), the switchable charts split by game mode, vessel and element, and with an admin key each event's weekly rows and the plays per mode, vessel, intensity and week. Aggregates only. | Also `website.traffic`: the website's visits by channel and source (LinkedIn, TikTok, Google, ...) from `/v1/traffic?game=website`, which the `data` view shows as **Website traffic** (`web:` nodes, lens `data-website-visits`).

**Where the data lives.** The game sends every event to Froglet Analytics (`Tools/Analytics/server/`, on the Oracle
VM; `serverUrl` in `Assets/Resources/FrogletAnalyticsConfig.asset`) and to UGS Analytics. The schema is
`Docs/Analytics/EVENT_SCHEMA.json`.

**How to refresh.**
`FROGLET_ANALYTICS_KEY=<read or admin key> python3 Tools/Build/froglet_atlas/fetch_analytics.py [--days 90]`
from any machine that can reach the server (keys are made with `analytics_server.py key read <name>` on the VM; they
never ship and are never committed). `--from <file>` writes a snapshot someone fetched elsewhere.

**Privacy.** The script drops every per-player structure the routes can answer (people, profiles, lifespans,
whales), and refuses to write a file holding a string shaped like a player id. `aggregates.db`, which the SQL reads,
holds no player ids by design.

**Hook it up with the froglet.games hosting move (Garrett, 2026-12-11).** Garrett asked that Shombith connect
the atlas to live analytics as part of moving hosting to froglet.games ("please be sure that shombith hooks this up
as part of his move to froglet.games hosting"). What that takes:

1. **The address.** When the analytics server gets its froglet.games name, change `serverUrl` in
   `Assets/Resources/FrogletAnalyticsConfig.asset` (the game and this fetch both read it), or set
   `FROGLET_ANALYTICS_URL` where the fetch runs while the game still points at the old host.
2. **A key.** Make a read key (`analytics_server.py key read atlas`), or an admin key if the atlas should get the
   weekly event rows and plays per mode, vessel and intensity. Put it where the fetch runs as
   `FROGLET_ANALYTICS_KEY`: a secret on the Claude cloud environment, or the website's Worker or CI secret store.
   Never in the repo.
3. **Reachable.** Cloud sessions go through a proxy that refused the sslip.io host (403). Add the new froglet.games
   analytics host to the environment's network allowlist, or run the fetch next to the server.
4. **Refresh on a schedule.** Run `fetch_analytics.py` after the server's nightly job and commit `live.json` (or have
   the website serve the same answers to the atlas page directly, behind the roster-only read rule in
   `Docs/LoopAtlas/web/atlas-rules.js`). Then `python3 -m Tools.Build.froglet_atlas check` and the `data` view shows
   live matches, players, finish, rematch, win, abandon and flight time per mode, vessel and loop.

Done when `live.json` holds real numbers from the froglet.games server and refreshes without anyone running it.

**Status (2026-12-05).** Not fetched yet: the cloud session that built this could not reach the VM and had no key.
Checked end to end against a local copy of the server with made-up events (fetch, then the `data` view's 11 lenses).
