"""The instrumentation pages Froglet Atlas reads (Shombith, 2026-12-13: "the instrumentation that we have in Froglet
Analytics should be completely added to the atlas", in time for Ian's next play test). Two read pages; any read key.

  GET /v1/instrumentation   every event of the game's list: when it was last seen, on which builds (with their app
                            versions) and devices, and whether the NEWEST version of each build has sent it. An event
                            the newest build never sent is the thing to look at before a test.
  GET /v1/live              the newest events of the last few minutes, to watch a play test as it happens: each one's
                            build, version and device, which of its parameters arrived, and a short tag per player.

Neither page carries a player id. The live page's tag is a salted hash of the id and the UTC day: the same player has
the same tag all day (so one person's test can be followed), a new one tomorrow, and the tag cannot be turned back into
the id. Parameter values are shown only for numbers, true/false and the named categories in CATEGORIES (modes, vessels,
elements, reasons); every other string (ids, labels, stack frames) shows only that it arrived.
"""
import hashlib
import json
from datetime import datetime, timedelta, timezone

import analytics_store as S

WINDOW_DAYS = 30                 # how far back /v1/instrumentation reads the raw events (the day index keeps it cheap)
LIVE_MAX_MINUTES = 180
LIVE_MAX_ROWS = 5000             # rows read for one live page, newest first; the page shows at most `limit` of them
# string parameters whose values are categories, never a person or free text: shown on the live page
CATEGORIES = frozenset((
    "game_mode", "vessel_class", "from_vessel_class", "vessel", "element", "element_secondary", "domain",
    "ai_difficulty", "reason", "source", "launch_kind", "scene", "provider", "account_type", "how", "step_id",
    "step_name", "setting", "app_state", "action_type", "quest", "quest_id", "exception_type"))
NUMBERS = frozenset(("int", "long", "float", "bool"))


def _day(ms):
    return S.day_of(ms)


def _since_day(now, days):
    return (datetime.fromtimestamp(now / 1000, tz=timezone.utc) - timedelta(days=days - 1)).strftime("%Y-%m-%d")


def schema_parameters(schema):
    """{event: {parameter: {"type", "optional"}}} from an EVENT_SCHEMA.json dict."""
    out = {}
    for name, spec in (schema.get("events") or {}).items():
        params = (spec or {}).get("parameters") or {}
        out[name] = {p: {"type": (d or {}).get("type") or "string", "optional": bool((d or {}).get("optional"))}
                     for p, d in params.items()}
    return out


def instrumentation(raw, agg, expected, now=None):
    """GET /v1/instrumentation. raw: a read connection to events.db; agg: one to aggregates.db or None; expected: the
    game's event list. Each event's status: current (the newest version of some build sent it), recent (seen in the
    last WINDOW_DAYS, but not by a newest version), earlier (only before that), never."""
    now = now or S.now_ms()
    since = _since_day(now, WINDOW_DAYS)
    rows = raw.execute(
        "SELECT event, build_kind, COALESCE(app_version, ''), COALESCE(device, 'other'), MAX(received_ms), COUNT(*), "
        "MIN(day) FROM events WHERE day >= ? AND event <> '$identify' GROUP BY 1, 2, 3, 4", (since,)).fetchall()
    # the newest version of each build: the one that first appeared most recently (then the latest heard from)
    versions = {}
    for event, kind, version, device, last_ms, n, first_day in rows:
        if not version:
            continue
        v = versions.setdefault((kind, version), [first_day, last_ms])
        v[0], v[1] = min(v[0], first_day), max(v[1], last_ms)
    current = {}
    for (kind, version), (first_day, last_ms) in versions.items():
        best = current.get(kind)
        if best is None or (first_day, last_ms) > (best["first_day"], best["last_ms"]):
            current[kind] = {"version": version, "first_day": first_day, "last_ms": last_ms}

    events = {}

    def entry(name):
        return events.setdefault(name, {"expected": name in expected, "status": "never", "first_day": None,
                                        "last_day": None, "last_ms": None, "rows": 0, "builds": {}, "devices": {},
                                        "on_current": [], "history_only": False})

    for name in expected:
        if name != "$identify":
            entry(name)
    for event, kind, version, device, last_ms, n, first_day in rows:
        e = entry(event)
        e["rows"] += n
        e["last_ms"] = max(e["last_ms"] or 0, last_ms)
        b = e["builds"].setdefault(kind, {"last_ms": 0, "last_day": None, "rows": 0, "versions": []})
        b["last_ms"] = max(b["last_ms"], last_ms)
        b["rows"] += n
        if version and version not in b["versions"]:
            b["versions"].append(version)
        d = e["devices"].setdefault(device, {"last_ms": 0, "last_day": None})
        d["last_ms"] = max(d["last_ms"], last_ms)
        if version and current.get(kind, {}).get("version") == version and kind not in e["on_current"]:
            e["on_current"].append(kind)

    if agg is not None:                         # all time, by day: the history before the raw window, PostHog's too
        try:
            history = agg.execute("SELECT event, build_kind, COALESCE(device, 'other'), MIN(day), MAX(day), "
                                  "MIN(imported) FROM daily_events WHERE event <> '$identify' "
                                  "GROUP BY 1, 2, 3").fetchall()
        except Exception:                       # an aggregates file from before daily_events had a device column
            history = []
        live_seen = set()
        for event, kind, device, first_day, last_day, imp_min in history:
            e = entry(event)
            e["first_day"] = min(filter(None, (e["first_day"], first_day)))
            e["last_day"] = max(filter(None, (e["last_day"], last_day)))
            b = e["builds"].setdefault(kind, {"last_ms": 0, "last_day": None, "rows": 0, "versions": []})
            b["last_day"] = max(filter(None, (b["last_day"], last_day)))
            d = e["devices"].setdefault(device, {"last_ms": 0, "last_day": None})
            d["last_day"] = max(filter(None, (d["last_day"], last_day)))
            if not imp_min:
                live_seen.add(event)
        for name, e in events.items():
            e["history_only"] = bool(e["last_day"]) and name not in live_seen and not e["rows"]

    for e in events.values():
        if e["last_ms"]:
            e["last_day"] = max(filter(None, (e["last_day"], _day(e["last_ms"]))))
        for part in list(e["builds"].values()) + list(e["devices"].values()):
            if part["last_ms"]:
                part["last_day"] = max(filter(None, (part["last_day"], _day(part["last_ms"]))))
            elif "last_ms" in part:
                part["last_ms"] = None
        for kind, b in e["builds"].items():         # newest first, the last few only
            b["versions"] = sorted(b["versions"], key=lambda v, k=kind: versions.get((k, v), ["", 0]), reverse=True)[:6]
        e["on_current"].sort()
        e["status"] = ("current" if e["on_current"] else "recent" if e["rows"] else
                       "earlier" if e["last_day"] else "never")
    counts = {}
    for e in events.values():
        counts[e["status"]] = counts.get(e["status"], 0) + 1
    return {"generated_ms": now, "window_days": WINDOW_DAYS, "since": since, "current": current, "counts": counts,
            "events": dict(sorted(events.items()))}


def tag_of(distinct_id, now):
    """The live page's name for a player: the same all UTC day, never the id, not reversible."""
    return hashlib.sha256(f"atlas-live|{_day(now)}|{distinct_id}".encode()).hexdigest()[:8]


def _shown(value, spec, name):
    kind = spec["type"]
    if kind in NUMBERS and isinstance(value, (bool, int, float)):
        return value
    if kind == "string" and name in CATEGORIES and isinstance(value, (str, int, float)):
        return str(value)[:40]
    return True


def _empty(value):
    return value is None or value == "" or value == []


def live(raw, q, params, now=None):
    """GET /v1/live?minutes=&build=&version=&device=&who=&limit=. params: schema_parameters() of the game."""
    now = now or S.now_ms()
    minutes = q.get("minutes") or "15"
    if not minutes.isdigit() or not 1 <= int(minutes) <= LIVE_MAX_MINUTES:
        raise S.Invalid(f"minutes must be 1 to {LIVE_MAX_MINUTES}")
    limit = q.get("limit") or "200"
    if not limit.isdigit() or not 1 <= int(limit) <= 500:
        raise S.Invalid("limit must be 1 to 500")
    build = q.get("build") or None
    if build in ("all",):
        build = None
    if build and build not in S.BUILD_KINDS:
        raise S.Invalid(f"build must be one of {list(S.BUILD_KINDS)}")
    device = q.get("device") or "all"
    if device != "all" and device not in S.DEVICE_GROUPS:
        raise S.Invalid(f"device must be one of {['all'] + list(S.DEVICE_GROUPS)}")
    version = q.get("version") or None
    if version and len(version) > 60:
        raise S.Invalid("version is too long")
    who = q.get("who") or None
    if who and not (len(who) == 8 and all(c in "0123456789abcdef" for c in who)):
        raise S.Invalid("who is an 8-letter tag from this page")
    since_ms = now - int(minutes) * 60_000
    # received in the window; `day` is the event's own day, so allow two days for a batch a closed game sent late
    where, args = "day >= ? AND received_ms >= ? AND event <> '$identify'", [_day(since_ms - 2 * 86_400_000), since_ms]
    if build:
        where += " AND build_kind = ?"
        args.append(build)
    if version:
        where += " AND app_version = ?"
        args.append(version)
    if device != "all":
        members = S.DEVICE_GROUPS[device]
        where += f" AND device IN ({','.join('?' * len(members))})"
        args += list(members)
    rows = raw.execute(f"SELECT received_ms, ts_ms, event, distinct_id, build_kind, app_version, device, props "
                       f"FROM events WHERE {where} ORDER BY received_ms DESC, id DESC LIMIT {LIVE_MAX_ROWS}",
                       args).fetchall()
    players, out = {}, []
    for received, ts, event, player, kind, ver, dev, raw_props in rows:
        tag = tag_of(player, now)
        try:
            props = json.loads(raw_props) if raw_props else {}
        except ValueError:
            props = {}
        ai = props.get("session_class") == "ai-test"
        p = players.setdefault(tag, {"who": tag, "build_kind": kind, "app_version": ver, "device": dev,
                                     "first_ms": received, "last_ms": received, "events": 0, "ai_test": ai})
        p["first_ms"] = min(p["first_ms"], received)
        p["events"] += 1
        p["ai_test"] = p["ai_test"] and ai
        if (who and tag != who) or len(out) >= int(limit):
            continue
        spec = params.get(event)
        shown, missing = {}, []
        if spec is not None:
            for name, s in spec.items():
                if name in props and not _empty(props[name]):
                    shown[name] = _shown(props[name], s, name)
                elif not s["optional"]:
                    missing.append(name)
        out.append({"ms": received, "ts_ms": ts, "event": event, "who": tag, "build_kind": kind, "app_version": ver,
                    "device": dev, "ai_test": ai, "listed": spec is not None, "params": shown, "missing": missing})
    return {"generated_ms": now, "minutes": int(minutes), "build": build or "all", "version": version,
            "device": device, "who": who, "players": sorted(players.values(), key=lambda p: -p["last_ms"]),
            "events": out, "more": len(rows) >= LIVE_MAX_ROWS}
