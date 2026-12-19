"""Snapshot Froglet Analytics into Docs/LoopAtlas/views-in/analytics/live.json for the atlas's `data` view.

The game's telemetry goes to Froglet Analytics (Tools/Analytics/server, Shombith's server on the Oracle VM; the address
is `serverUrl` in Assets/Resources/FrogletAnalyticsConfig.asset). Reading needs a key that never ships:

    FROGLET_ANALYTICS_KEY=<read or admin key> python3 Tools/Build/froglet_atlas/fetch_analytics.py [--days 90]

- A read key gets the console's pages (overview, retention, FTUE, economy, social, Toybox, data health) and the
  switchable charts split by game mode, vessel and element.
- The website's traffic (game `website`, Tools/Analytics/server/analytics_traffic.py): channels and sources (LinkedIn,
  TikTok, Google, ...), campaigns, landing pages and clicks out, under `website.traffic`. Counts only.
- An admin key also gets every event's weekly row counts and the plays per game mode and vessel by week, through the
  server's read-only SQL guard on aggregates.db (which holds no player ids).

Only aggregates are kept: any list of players or profiles a route might answer is dropped before writing, and the
snapshot is checked for anything shaped like a player id. `FROGLET_ANALYTICS_URL` overrides the server address.
`--from FILE` writes a snapshot from a JSON file someone fetched elsewhere (same shape), so a person can run the fetch
on their own computer and hand the file over.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
OUT = REPO / "Docs" / "LoopAtlas" / "views-in" / "analytics" / "live.json"
CONFIG = REPO / "Assets" / "Resources" / "FrogletAnalyticsConfig.asset"

PAGES = ("overview", "retention", "ftue", "economy", "social", "freestyle", "health")
SERIES_MEASURES = ("matches", "players", "finished_pct", "rematch_pct", "flight_min", "win_pct", "abandon_pct")
SERIES_BY = ("game_mode", "vessel_class", "element")
FREESTYLE = ("freestyle_entries", "freestyle_players", "freestyle_minutes", "freestyle_switches")
# Keys whose values are per-player rows. Never written.
DROP_KEYS = {"people", "players_list", "lifespans", "profiles", "person", "timeline", "player_ids", "distinct_id",
             "player_id", "display_name", "whales_2000"}
SQL = {
    # every event's rows per ISO week and build kind (aggregates.db daily_events: no player)
    "events_weekly": "SELECT event, strftime('%Y-W%W', day) AS week, build_kind, SUM(rows) AS rows "
                     "FROM daily_events GROUP BY event, week, build_kind ORDER BY week",
    # plays per mode, vessel and week (aggregates.db plays: NO player id by design)
    "plays_weekly": "SELECT game_mode, vessel_class, intensity, strftime('%Y-W%W', day) AS week, build_kind, "
                    "COUNT(*) AS plays, SUM(completed) AS finished, SUM(rematched) AS rematched, SUM(won) AS won, "
                    "SUM(abandoned) AS abandoned, ROUND(SUM(flight_time_seconds)/60.0, 1) AS flight_min "
                    "FROM plays GROUP BY game_mode, vessel_class, intensity, week, build_kind",
}


def server_url() -> str:
    if os.environ.get("FROGLET_ANALYTICS_URL"):
        return os.environ["FROGLET_ANALYTICS_URL"].rstrip("/")
    m = re.search(r"serverUrl:\s*(\S+)", CONFIG.read_text(encoding="utf-8")) if CONFIG.exists() else None
    if not m:
        sys.exit("No server address: set FROGLET_ANALYTICS_URL.")
    return m.group(1).rstrip("/")


def call(base: str, key: str, path: str, body: dict | None = None):
    req = urllib.request.Request(base + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                                          "User-Agent": "froglet-atlas-fetch"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return {"_error": e.code, "_why": e.read().decode(errors="replace")[:300]}
    except (urllib.error.URLError, TimeoutError) as e:
        return {"_error": "network", "_why": str(e)[:300]}


def scrub(x):
    """Drop per-player structures recursively."""
    if isinstance(x, dict):
        return {k: scrub(v) for k, v in x.items() if k not in DROP_KEYS}
    if isinstance(x, list):
        return [scrub(v) for v in x]
    return x


# UGS player ids are 28-char base62-ish tokens; a snapshot must not carry one.
_ID_SHAPE = re.compile(r"\b[A-Za-z0-9]{24,32}\b")


def check_clean(snap: dict) -> list[str]:
    text = json.dumps(snap)
    hits = [h for h in _ID_SHAPE.findall(text) if any(c.isdigit() for c in h) and any(c.isalpha() for c in h)]
    return sorted(set(hits))[:5]


def fetch(base: str, key: str, days: int) -> dict:
    snap = {"schema": 1, "fetched": _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat(),
            "server": base, "days": days, "build": "release", "pages": {}, "series": {}, "sql": {}}
    me = call(base, key, "/v1/me")
    if "_error" in me:
        sys.exit(f"The server refused the key or could not be reached: {me}")
    snap["admin"] = bool(me.get("admin"))
    for page in PAGES:
        q = f"?days={days}" if page == "health" else f"?build=release&days={days}"
        snap["pages"][page] = scrub(call(base, key, f"/v1/{page}{q}"))
    for measure in SERIES_MEASURES:
        for by in SERIES_BY:
            snap["series"][f"{measure}.{by}"] = scrub(call(
                base, key, f"/v1/series?measure={measure}&by={by}&over=none&build=release&days={days}"))
    for measure in FREESTYLE:
        snap["series"][f"{measure}.vessel_class"] = scrub(call(
            base, key, f"/v1/series?measure={measure}&by=vessel_class&over=none&build=release&days={days}"))
    # the website's visits and where they came from (Shombith, 2026-12-15); a server without the website says so
    tdays = days if days in (1, 7, 14, 30, 90, 365) else 90
    traffic = call(base, key, f"/v1/traffic?game=website&build=release&days={tdays}")
    snap["website"] = {"traffic": scrub(traffic)}
    snap["series"]["events.week"] = scrub(call(base, key, f"/v1/series?measure=events&by=none&over=week&build=all&days={days}"))
    if snap["admin"]:
        for name, sql in SQL.items():
            snap["sql"][name] = call(base, key, "/v1/query", {"sql": sql})
    return snap


def write(snap: dict, out: Path = OUT) -> None:
    bad = check_clean(snap)
    if bad:
        sys.exit(f"Refusing to write: the snapshot holds strings shaped like player ids ({bad}).")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(snap, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, admin={snap.get('admin')})")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--from", dest="src", help="write a snapshot fetched elsewhere (JSON, same shape)")
    ap.add_argument("--out", type=Path, default=OUT, help="where to write (default: the committed snapshot)")
    a = ap.parse_args(argv)
    if a.src:
        write(scrub(json.loads(Path(a.src).read_text(encoding="utf-8"))), a.out)
        return 0
    key = os.environ.get("FROGLET_ANALYTICS_KEY")
    if not key:
        sys.exit("Set FROGLET_ANALYTICS_KEY to a read or admin key of the Froglet Analytics server.")
    write(fetch(server_url(), key, a.days), a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
