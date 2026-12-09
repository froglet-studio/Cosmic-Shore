# Analytics snapshot (views-in/analytics)

What the Froglet Atlas `data` view reads for live numbers (`Tools/Build/froglet_atlas/views/data.py`). Without
`live.json` the view still shows every event, the loops each measures (`Docs/LoopAtlas/instrumentation.yaml` and
the loops' own `measure`) and the blind spots; the snapshot adds the numbers.

| File | Holds |
| --- | --- |
| `live.json` | Answers of the Froglet Analytics server's read routes for the last N days, release builds: the console pages (overview, retention, FTUE, economy, social, Toybox, data health), the switchable charts split by game mode, vessel and element, and with an admin key each event's weekly rows and the plays per mode, vessel, intensity and week. Aggregates only. |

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

**Status (2026-12-05).** Not fetched yet: the cloud session that built this could not reach the VM and had no key.
Checked end to end against a local copy of the server with made-up events (fetch, then the `data` view's 11 lenses).
