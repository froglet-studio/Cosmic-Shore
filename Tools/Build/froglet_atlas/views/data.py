"""Instrumentation view (`data`): every analytics event and KPI, the loops each measures, and their live numbers.

Reads the repo (Docs/Analytics/EVENT_SCHEMA.json, Docs/LoopAtlas/instrumentation.yaml, the loops' `measure` events,
Tools/Analytics/server/mode_elements.json) and the committed snapshot Docs/LoopAtlas/views-in/analytics/live.json
(fetch_analytics.py; aggregates only). Without a snapshot the view still shows what is instrumented and what is not:
events the game sends, loop measures that are proposed but not sent yet, and loops nothing measures.

Lenses keyed by loop (`L:`), game mode (`GM:`), vessel (`V:`) and event (`ev:`): plays, finished, rematch and win
rates, players, flight minutes, event rows; plus `instrumented`, how many events measure a loop (0 is a blind spot).
"""
import collections
import json

import froglet_atlas as fa

GROUPS = [("play", "Play", "A match: start, end, rematch, quit."), ("sitting", "Sittings", "The app opening and closing."),
          ("activation", "Activation", "First launch and the FTUE."), ("toybox", "Toybox", "Free flight in the menu."),
          ("progress", "Progress", "Unlocks and quests."), ("economy", "Economy", "Crystals in and out."),
          ("social", "Social", "Friends, parties, shares."), ("app", "App", "Settings, buttons, sign-in, ads."),
          ("health", "Health", "Errors and failed saves."),
          ("proposed", "Proposed, not sent yet", "Events loops name as their measure that the game does not send.")]


def _path(d, dotted):
    cur = d
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _series_values(snap, key):
    """{key: value} from a /v1/series answer split by one dimension (over=none)."""
    s = (snap.get("series") or {}).get(key) or {}
    out = {}
    for p in s.get("points") or []:
        if p.get("key") is not None and p.get("value") is not None:
            out[str(p["key"])] = p["value"]
    if not out and isinstance(s.get("totals"), dict):
        out = {str(k): v for k, v in s["totals"].items() if isinstance(v, (int, float))}
    return out


def build(ctx):
    schema = ctx.json("Docs/Analytics/EVENT_SCHEMA.json", {}).get("events", {})
    imap = ctx.yaml("Docs/LoopAtlas/instrumentation.yaml", {}) or {}
    modes = ctx.json("Tools/Analytics/server/mode_elements.json", {}).get("modes", {})
    snap_path = ctx.snapshot("analytics") / "live.json"
    snap = json.loads(snap_path.read_text(encoding="utf-8")) if snap_path.exists() else {}
    M = ctx.model
    loops = {n["id"]: n for n in M["nodes"]}
    v = fa.View("data", "Instrumentation", "data", order=85, root_name="Instrumentation", root_kind="root",
                blurb="Every analytics event and KPI, the loops each one measures, and the live numbers behind them.",
                kinds={"group": {"label": "Group"}, "event": {"label": "Event", "color": "#58b4f0"},
                       "metric": {"label": "KPI", "color": "#5bd38a"}, "mode": {"label": "Game mode"},
                       "gap": {"label": "Blind spot", "color": "#e8452c"}},
                status={"sent": "#5bd38a", "proposed": "#f7c948", "blind": "#e8452c", "quiet": "#9aa7b8"},
                rels={"measures": "Measures"}, lens="instrumented",
                src=["Docs/Analytics/EVENT_SCHEMA.json", "Docs/LoopAtlas/instrumentation.yaml",
                     "Docs/LoopAtlas/views-in/analytics/live.json"], color="#58b4f0")
    ev_root = v.bucket("data", "events", "Events", d="What the game sends to Froglet Analytics and UGS, by family.")
    gid = {g: v.bucket(ev_root, f"events/{g}", name, d=d) for g, name, d in GROUPS}
    # event rows from the snapshot (admin key): event -> total rows, and per week
    rows, weeks = collections.Counter(), collections.defaultdict(collections.Counter)
    ew = (snap.get("sql") or {}).get("events_weekly") or {}
    if ew.get("columns"):
        cols = ew["columns"]
        for r in ew.get("rows", []):
            row = dict(zip(cols, r))
            if row.get("build_kind") in ("release", "web", None):
                rows[row["event"]] += row.get("rows") or 0
                weeks[row["event"]][row["week"]] += row.get("rows") or 0
    measured_by = collections.defaultdict(list)
    ev_map = imap.get("events", {})
    names = list(dict.fromkeys(list(schema) + list(ev_map)))
    for e in names:
        meta, link = schema.get(e, {}), ev_map.get(e, {})
        params = meta.get("parameters", {})
        targets = [f"L:{x}" for x in link.get("loops", []) if x in loops]
        rid = f"ev:{e}"
        facts = [["Sent to", "Froglet Analytics and UGS" if e in schema else "not in the schema"]]
        if params:
            facts.append(["Parameters", ", ".join(params)])
        if e in rows:
            facts.append(["Rows (release, snapshot window)", rows[e]])
        v.add(rid, "event", e, gid.get(link.get("group", "app"), gid["app"]),
              d=link.get("note") or fa.first_sentences(meta.get("description", "")), f=facts,
              st="sent" if e in schema else "proposed", tg=[link.get("group", "")] + list(params)[:8],
              m={"rows": rows[e]} if e in rows else None, src="Docs/Analytics/EVENT_SCHEMA.json")
        if targets:
            v.rel(rid, "measures", targets, reverse=False)
            for t in targets:
                measured_by[t].append(rid)
    # loop measures (model/loops/*.yaml): the loops view already relates loops to ev:<event>
    for lid, n in loops.items():
        mz = n.get("measure") or {}
        e = mz.get("event")
        if not e:
            continue
        rid = f"ev:{e}"
        if rid not in v.records:
            v.add(rid, "event", e, gid["proposed"], ly=mz.get("in") or "x", st="proposed",
                  d=f"Proposed measure of {n['name']}: {mz.get('target', '')}".strip(),
                  f=[["Parameters", ", ".join(mz.get("params", []))], ["Target", mz.get("target", "")],
                     ["New pilots, by Activation phase " + str(mz.get("first", "")), mz.get("expect", "")]],
                  tg=["proposed"] + mz.get("params", []), src=f"Docs/LoopAtlas/model/loops (measure of {lid})")
        v.rel(rid, "measures", f"L:{lid}", reverse=False)
        if rid not in measured_by[f"L:{lid}"]:
            measured_by[f"L:{lid}"].append(rid)
    # KPIs
    kp = v.bucket("data", "metrics", "KPIs", d="The numbers the studio steers by, with the loop each reads.")
    pages = snap.get("pages") or {}
    retention = pages.get("retention") or {}
    coh = retention.get("cohorts") or []
    ret = {}
    if coh:
        players = sum(c.get("players") or 0 for c in coh)
        if players:
            ret["d1_retention"] = round(100 * sum(c.get("returned_d1") or 0 for c in coh) / players, 1)
            ret["d7_retention"] = round(100 * sum(c.get("returned_d7") or 0 for c in coh) / players, 1)
    kpi_values = {}
    for slug, k in (imap.get("metrics") or {}).items():
        val = ret.get(slug)
        src = k.get("from", "")
        if val is None and src.startswith("series."):
            s = (snap.get("series") or {}).get(src.split(".")[1] + ".vessel_class") or {}
            tot = s.get("totals")
            val = sum(x for x in tot.values() if isinstance(x, (int, float))) if isinstance(tot, dict) else None
        elif val is None:
            head, _, rest = src.partition(".")
            val = _path(pages.get(head) or {}, rest) if rest else None
        rid = f"metric:{slug}"
        targets = [f"L:{x}" for x in k.get("loops", []) if x in loops]
        v.add(rid, "metric", k.get("name", slug), kp, d=k.get("note"),
              f=[["Value", f"{val} {k.get('unit', '')}".strip() if val is not None else "no snapshot yet"],
                 ["Computed by", f"Froglet Analytics /v1/{src.split('.')[0]}"]],
              st="sent" if val is not None else "quiet", m={"value": val} if isinstance(val, (int, float)) else None,
              src="Docs/LoopAtlas/instrumentation.yaml")
        if isinstance(val, (int, float)):
            kpi_values[rid] = val
        if targets:
            v.rel(rid, "measures", targets, reverse=False)
    # blind spots: loops nothing measures, on the Current layer
    gaps = v.bucket("data", "gaps", "Blind spots", k="group",
                    d="Loops on the Current layer that no event measures: the map cannot tell how often they happen.")
    for lid, n in loops.items():
        if f"L:{lid}" not in measured_by and not n.get("in") and n.get("kind") != "fleet":
            v.add(f"bucket:data/gap/{lid}", "gap", n["name"], gaps, st="blind",
                  d=f"No event counts a pass of {n['name']}.", f=[["Loop", n["name"], f"L:{lid}"]])
    # game modes -> round loops (instrumentation.yaml modes)
    mm = imap.get("modes") or {}

    def loop_of_mode(mode):
        if mode in (mm.get("arena") or {}):
            return mm["arena"][mode]
        el = (modes.get(mode) or [None])[0]
        return (mm.get("element") or {}).get(el, mm.get("none"))

    # live lenses from the series snapshot
    for measure, label, unit, rollup in (("matches", "Matches", "matches", "sum"), ("players", "Players", "players", "max"),
                                         ("finished_pct", "Finished", "%", "mean"), ("rematch_pct", "Rematch", "%", "mean"),
                                         ("win_pct", "Win rate", "%", "mean"), ("abandon_pct", "Quit rate", "%", "mean"),
                                         ("flight_min", "Flight minutes per play", "min", "mean")):
        values = {}
        for key, prefix in (("game_mode", "GM:"), ("vessel_class", "V:")):
            for k, val in _series_values(snap, f"{measure}.{key}").items():
                values[prefix + k] = val
        if measure == "matches":  # additive: roll the modes up into their round loops
            per_loop = collections.Counter()
            for k, val in _series_values(snap, f"{measure}.game_mode").items():
                lid = loop_of_mode(k)
                if lid:
                    per_loop[f"L:{lid}"] += val
            values.update(per_loop)
        if values:
            v.lens_add(f"data-{measure.replace('_', '-')}", label, values, unit=unit, rollup=rollup,
                       src="views-in/analytics/live.json (/v1/series)")
    for measure in ("freestyle_minutes", "freestyle_entries"):
        vals = {f"V:{k}": x for k, x in _series_values(snap, f"{measure}.vessel_class").items()}
        if vals:
            v.lens_add(f"data-{measure.replace('_', '-')}", measure.replace("_", " ").capitalize() + " (Toybox)", vals,
                       unit="min" if "minutes" in measure else "entries", src="views-in/analytics/live.json")
    if rows:
        v.lens_add("data-event-rows", "Event rows", {f"ev:{k}": n for k, n in rows.items()}, unit="rows",
                   src="views-in/analytics/live.json (admin: daily_events)")
    if kpi_values:
        v.lens_add("data-kpi", "KPI value", kpi_values, rollup="none", src="views-in/analytics/live.json")
    v.lens_add("instrumented", "Events measuring it", {k: len(x) for k, x in measured_by.items()} |
               {f"L:{lid}": 0 for lid in loops if f"L:{lid}" not in measured_by}, unit="events",
               src="Docs/LoopAtlas/instrumentation.yaml + loop measures")
    v.records["data"]["f"] = [["Events in the schema", len(schema)], ["Loops measured", len(measured_by)],
                              ["Snapshot", (snap.get("fetched") or "none yet")[:10]]]
    return v
