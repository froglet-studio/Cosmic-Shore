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
    full = ctx.json("Docs/Analytics/EVENT_SCHEMA.json", {})
    schema = full.get("events", {})
    imap = ctx.yaml("Docs/LoopAtlas/instrumentation.yaml", {}) or {}
    modes = ctx.json("Tools/Analytics/server/mode_elements.json", {}).get("modes", {})
    snap_path = ctx.snapshot("analytics") / "live.json"
    snap = json.loads(snap_path.read_text(encoding="utf-8")) if snap_path.exists() else {}
    M = ctx.model
    loops = {n["id"]: n for n in M["nodes"]}
    v = fa.View("data", "Instrumentation", "data", order=85, root_name="Instrumentation", root_kind="root",
                blurb="Every analytics event and KPI, the loops each one measures, and the live numbers behind them. Blind "
                      "spots is the plan to measure every loop; colour any view by Measurement to see which loops wait.",
                kinds={"group": {"label": "Group"}, "event": {"label": "Event", "color": "#58b4f0"},
                       "param": {"label": "Parameter", "color": "#8fc9f5"},
                       "field": {"label": "Envelope field", "color": "#9aa7b8"},
                       "property": {"label": "Player property", "color": "#b49af0"},
                       "query": {"label": "Query", "color": "#f7c948"},
                       "live": {"label": "Live test", "color": "#5bd38a"},
                       "metric": {"label": "KPI", "color": "#5bd38a"}, "mode": {"label": "Game mode"},
                       "gap": {"label": "Blind spot", "color": "#e8452c"}},
                status={"sent": "#5bd38a", "proposed": "#f7c948", "blind": "#e8452c", "quiet": "#9aa7b8"},
                rels={"measures": "Measures", "wouldMeasure": "Would measure (proposed)", "code": "Fires in (code)",
                      "about": "The loop", "reads": "Reads"}, lens="instrumented",
                src=["Docs/Analytics/EVENT_SCHEMA.json", "Docs/LoopAtlas/instrumentation.yaml",
                     "Docs/LoopAtlas/instrumentation-plan.yaml", "Docs/LoopAtlas/views-in/analytics/live.json"], color="#58b4f0")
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
        for name, spec in params.items():   # every parameter its own place under the event (Shombith, 2026-12-13)
            v.add(f"evp:{e}.{name}", "param", name, rid, d=(spec or {}).get("description", ""),
                  f=_param_facts(spec or {}, meta.get("sinks")), tg=[(spec or {}).get("type", "")],
                  src="Docs/Analytics/EVENT_SCHEMA.json")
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
    _schema_parts(v, full)
    plan_summary = _plan(v, ctx, loops, measured_by, schema, v.records)
    # game modes -> round loops (instrumentation.yaml modes)
    mm = imap.get("modes") or {}

    party = set(ctx.json("Tools/Analytics/server/mode_elements.json", {}).get("party") or [])

    def loop_of_mode(mode):
        if mode in (mm.get("arena") or {}):
            return mm["arena"][mode]
        if mode in party:  # a party card has an element for its genre, but it is a Party game (round.party)
            return mm.get("none")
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
    # a category per Current loop: measured, countable by splitting a sent event, planned (code moment found or not), no plan
    v.lens_add("measurable", "Measurement", plan_summary["lens"], kind="category", rollup="share",
               categories=[{"name": MEASURABLE_LABEL[k], "family": MEASURABLE_FAMILY[k], "d": MEASURABLE[k].split(": ", 1)[-1]}
                           for k in MEASURABLE],
               src="Docs/LoopAtlas/instrumentation.yaml + instrumentation-plan.yaml + loop measures")
    v.records["data"]["f"] = [["Events in the schema", len(schema)], ["Loops measured", len(measured_by)],
                              ["Events proposed to cover the blind spots", plan_summary["events"]],
                              ["Snapshot", (snap.get("fetched") or "none yet")[:10]]]
    return v


SINK_NAMES = {"froglet": "Froglet Analytics", "ugs": "UGS Analytics"}


def _sinks(names) -> str:
    return " and ".join(SINK_NAMES.get(x, x) for x in names) if names else "Froglet Analytics and UGS"


def _param_facts(spec: dict, event_sinks=None) -> list:
    """A parameter's card: its type and the rules the schema sets on it, in words."""
    f = [["Type", spec.get("type", "string")], ["Optional", "yes" if spec.get("optional") else "no, always sent"],
         ["Sent to", _sinks(spec.get("sinks") or event_sinks)]]
    if spec.get("authority"):
        f.append(["Set by", "the server (the host)" if spec["authority"] == "server" else spec["authority"]])
    if spec.get("privacy"):
        f.append(["Privacy", spec["privacy"]])
    if spec.get("encoding"):
        f.append(["Encoding", spec["encoding"]])
    return f


def _schema_parts(v, full: dict):
    """The rest of EVENT_SCHEMA.json, so the atlas holds all of it: the envelope every event carries, the player
    properties, the documented queries, and the Live test place (the app fills it from Froglet Analytics)."""
    env = full.get("common_envelope") or {}
    box = v.bucket("data", "envelope", "Stamped on every event",
                   d=fa.first_sentences(env.get("$comment", "")) or "What Froglet Analytics stamps on every event.",
                   src="Docs/Analytics/EVENT_SCHEMA.json")
    for name, spec in env.items():
        if name.startswith("$") or not isinstance(spec, dict):
            continue
        v.add(f"env:{name}", "field", name, box, d=spec.get("description", ""), f=_param_facts(spec, ["froglet"]),
              tg=[spec.get("type", "")], src="Docs/Analytics/EVENT_SCHEMA.json")
    people = full.get("person_properties") or {}
    box = v.bucket("data", "player-properties", "Player properties",
                   d=fa.first_sentences(people.get("$comment", "")) or "What a player's profile holds.",
                   src="Docs/Analytics/EVENT_SCHEMA.json")
    for name, spec in people.items():
        if name.startswith("$") or not isinstance(spec, dict):
            continue
        v.add(f"pp:{name}", "property", name, box, d=spec.get("description", ""), f=_param_facts(spec, ["froglet"]),
              tg=[spec.get("type", "")], src="Docs/Analytics/EVENT_SCHEMA.json")
    queries = full.get("queries") or {}
    if queries:
        box = v.bucket("data", "queries", "Questions the events answer",
                       d="The questions the schema was built to answer, and the parameters each one needs.",
                       src="Docs/Analytics/EVENT_SCHEMA.json")
        for name, q in queries.items():
            needs = q.get("requires") or []
            v.add(f"query:{name}", "query", name.replace("_", " ").capitalize(), box,
                  d=" ".join(x for x in (q.get("description"), q.get("note")) if x),
                  f=[["Needs", ", ".join(needs)]], src="Docs/Analytics/EVENT_SCHEMA.json")
            users = [f"ev:{e}" for e, spec in (full.get("events") or {}).items()
                     if set(needs) & set((spec or {}).get("parameters") or {})]
            if users:
                v.rel(f"query:{name}", "reads", users, reverse=False)
    v.add("live:test", "live", "Live test", "data",
          d="Watch a play test as it happens: every event the game sends, newest first, with its build, version and "
            "device, and which of its parameters arrived. Each player shows as a short tag, never their id.",
          f=[["Reads", "Froglet Analytics /v1/live, through the atlas's own server"]],
          src="Tools/Analytics/server/analytics_instrumentation.py")


MEASURABLE = {  # what closes each Current loop's blind spot, best first; the `measurable` lens names each loop's one
    "sent": "Measured: the game sends an event",
    "covered": "Countable today: split a sent event",
    "found": "Planned: event and code moment found",
    "named": "Planned: event named, code moment to find",
    "blind": "Blind: no plan yet",
}
# the `measurable` lens's category names (best first) and their colour families in the worn set
MEASURABLE_LABEL = {"sent": "Measured", "covered": "Countable by a split", "found": "Event planned, code found",
                    "named": "Event named, code to find", "blind": "No plan"}
MEASURABLE_FAMILY = {"sent": "jade", "covered": "lime", "found": "gold", "named": "amber", "blind": "ruby"}


def _code_found(ctx, at: str, file_id: str) -> bool:
    """Whether the member `at` (m:<namespace>.<Type>.<Member>) is still declared in `file_id` (f:<path>)."""
    import re
    parts = at[2:].split(".")
    if len(parts) < 2 or not file_id.startswith("f:"):
        return False
    path = ctx.repo / file_id[2:]
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8", errors="ignore")
    return bool(re.search(rf"\b(class|struct)\s+{re.escape(parts[-2])}\b", text)) and \
        bool(re.search(rf"\b{re.escape(parts[-1])}\s*\(", text))


def _short(at: str) -> str:
    return ".".join(at[2:].split(".")[-2:])


def _plan(v, ctx, loops, measured_by, schema, records) -> dict:
    """The Blind spots group as a readable plan (Docs/LoopAtlas/instrumentation-plan.yaml): each Current loop no sent
    event counts, what closes it (a split of an event the game already sends, or a proposed event with the code moment
    it fires on), the proposed events in order of value, and the `measurable` lens across every view."""
    plan = ctx.yaml("Docs/LoopAtlas/instrumentation-plan.yaml", {}) or {}
    covered = {k: c for k, c in (plan.get("covered") or {}).items() if k in loops}
    events = dict(sorted((plan.get("events") or {}).items(), key=lambda kv: (kv[1].get("rank", 99), kv[0])))
    current = [lid for lid, n in loops.items() if not n.get("in") and n.get("kind") != "fleet"]
    # a covered loop is related to the sent event that counts it (and its pair: game_started for game_completed)
    for lid, c in covered.items():
        for e in [c.get("by")] + (["game_started"] if c.get("by") == "game_completed" else []):
            rid = f"ev:{e}"
            if e and rid in records:
                v.rel(rid, "measures", f"L:{lid}", reverse=False)
                if rid not in measured_by[f"L:{lid}"]:
                    measured_by[f"L:{lid}"].append(rid)
    sent_before = {lid for lid in current if lid not in covered and any(
        e[3:] in schema for e in measured_by.get(f"L:{lid}", []))}
    # which proposed event would count each loop, and whether its code moment is found
    plan_of, found = {}, {}
    for e, spec in events.items():
        code = spec.get("code") or []
        found[e] = sum(1 for c in code if _code_found(ctx, c.get("at", ""), c.get("file", "")))
        for lid in spec.get("loops") or []:
            if lid in loops:
                plan_of.setdefault(lid, []).append(e)
    cat = {}
    for lid in current:
        if lid in sent_before:
            cat[lid] = "sent"
        elif lid in covered:
            cat[lid] = "covered"
        elif lid in plan_of:
            cat[lid] = "found" if any(found[e] for e in plan_of[lid]) else "named"
        elif measured_by.get(f"L:{lid}"):
            cat[lid] = "named"   # its own `measure` names an event the game does not send yet
        else:
            cat[lid] = "blind"
    gaps_all = [lid for lid in current if cat[lid] != "sent"]
    open_loops = [lid for lid in gaps_all if cat[lid] != "covered"]
    planned_events = [e for e in events if any(l in loops for l in events[e].get("loops") or [])]
    needed = [e for e in planned_events if any(l in open_loops for l in events[e].get("loops") or [])]
    n_found = sum(1 for lid in open_loops if cat[lid] == "found")
    head = (f"{len(gaps_all)} Current loops had no sent event. {len(covered)} are countable today by splitting an event "
            f"the game already sends; {len(needed)} proposed events would cover the other {len(open_loops)}, "
            f"and the code moment is found for {n_found} of them" +
            (f" (plus {len(planned_events) - len(needed)} that {'measures' if len(planned_events) - len(needed) == 1 else 'measure'} deeper inside loops already countable)." if len(planned_events) > len(needed) else "."))
    gaps = v.bucket("data", "gaps", "Blind spots: the plan to measure every loop", k="group", st="blind",
                    hl=f"{len(open_loops)} loops to instrument · {len(needed)} events cover them · {len(covered)} countable today",
                    d=head + " Garrett, 2026-12-09: \"These should all be instrumented. Why: then we can measure when "
                      "people pass through these loops.\" Every event here is on the Proposed layer: nothing is sent "
                      "until someone builds it (Docs/Analytics/ANALYTICS_HANDOFF.md section 10 is the hand-off).",
                    f=[["Loops with no sent event", len(gaps_all)], ["Countable today by a split", len(covered)],
                       ["Loops waiting on an event", len(open_loops)], ["Events that would cover them", len(needed)],
                       ["Events proposed in all", len(planned_events)],
                       ["Loops whose code moment is found", n_found]],
                    src="Docs/LoopAtlas/instrumentation-plan.yaml")
    # 1. the events to add, in order of value
    ev_box = v.bucket(gaps, "gaps/events", "Events to add, in order of value", k="group",
                      hl=" · ".join(f"{i}. {e}" for i, e in enumerate(planned_events[:4], 1)),
                      d="Each one: when it fires, its parameters, the code moment (opens in the Code view) and the "
                        "loop measure it unlocks. Build them top first.")
    for i, e in enumerate(planned_events, 1):
        spec = events[e]
        rid = f"ev:{e}"
        code = spec.get("code") or []
        params = spec.get("params") or {}
        lids = [l for l in spec.get("loops") or [] if l in loops]
        f = [["Rank", f"{i} of {len(planned_events)}"], ["Fires when", spec.get("fires", "")],
             ["Parameters", ", ".join(f"{k} ({t})" for k, t in params.items())]]
        for c in code:
            ok = _code_found(ctx, c.get("at", ""), c.get("file", ""))
            f.append(["Fires in" if ok else "Fires in (moved: look again)", _short(c.get("at", "")), c.get("at", "")])
            f.append(["File", c.get("file", "")[2:].rsplit("/", 1)[-1], c.get("file", "")])
            if c.get("note"):
                f.append(["Where exactly", c["note"]])
        for lid in lids:
            phase = (spec.get("marks") or {}).get(lid)
            f.append(["Counts a pass of", loops[lid]["name"] + (f" (step: {phase})" if phase else ""), f"L:{lid}"])
        f += [["Unlocks", spec.get("unlocks", "")], ["Confidence", spec.get("confidence", "")]]
        if spec.get("pair"):
            f.append(["Paired with", spec["pair"], f"ev:{spec['pair']}"])
        if rid in records:  # a name the schema or a loop measure already holds: keep its card, add the plan
            records[rid].setdefault("f", []).extend(f)
            continue
        v.add(rid, "event", e, ev_box, ly="x", st="proposed", d=spec.get("fires", ""), f=f,
              hl=f"#{i} · {len(lids)} loop{'s' if len(lids) != 1 else ''} · {spec.get('confidence', '')}",
              tg=["proposed", "plan", spec.get("confidence", "")] + list(params)[:6], m={"rank": i},
              src="Docs/LoopAtlas/instrumentation-plan.yaml")
        targets = [c.get("at") for c in code if c.get("at")] + [c.get("file") for c in code if c.get("file")]
        v.rel(rid, "code", list(dict.fromkeys(targets)), reverse=False)
        v.rel(rid, "wouldMeasure", [f"L:{l}" for l in lids], reverse=False)
    # 2. the loops, one card each, grouped by what closes them
    boxes = {
        "covered": ("gaps/covered", "Countable today: split an event the game already sends",
                    "No new code: the event already carries the field that tells these loops apart."),
        "found": ("gaps/found", "Waiting on an event: code moment found",
                  "The event is specified and the method it fires in is found."),
        "named": ("gaps/named", "Waiting on an event: code moment to find",
                  "The loop names its event (its own measure or the plan), but no one has found where it fires."),
        "blind": ("gaps/blind", "No plan yet", "Nothing names an event for these loops."),
    }
    for key, (bkey, name, d) in boxes.items():
        members = [lid for lid in gaps_all if cat[lid] == key]
        if not members:
            continue
        box = v.bucket(gaps, bkey, name, k="group", d=d, st="blind" if key == "blind" else None,
                       hl=f"{len(members)} loops: " + ", ".join(loops[l]["name"] for l in members[:4]) +
                          (", …" if len(members) > 4 else ""))
        for lid in members:
            n = loops[lid]
            f = [["Loop", n["name"], f"L:{lid}"]]
            if key == "covered":
                c = covered[lid]
                d2 = f"Count `{c['by']}` split by {c.get('split', '')}. {c.get('note', '')}".strip()
                f.append(["Counted by", f"{c['by']} split by {c.get('split', '')}", f"ev:{c['by']}"])
                st = "sent"
            elif lid in plan_of:
                es = sorted(plan_of[lid], key=lambda e: lid not in (events[e].get("marks") or {}))
                spec = events[es[0]]
                code = next((c for c in spec.get("code") or [] if lid in (c.get("for") or [lid])), {})
                fires = spec.get("fires", "").rstrip(".")
                d2 = f"Proposed: `{es[0]}` fires when {fires[:1].lower() + fires[1:]}."
                for e in es:
                    f.append(["Proposed event", f"{e} (#{planned_events.index(e) + 1})", f"ev:{e}"])
                if code.get("at"):
                    f.append(["Fires in", _short(code["at"]), code["at"]])
                    f.append(["File", code.get("file", "")[2:].rsplit("/", 1)[-1], code.get("file", "")])
                phase = (spec.get("marks") or {}).get(lid)
                if phase:
                    f.append(["Marks the step", phase])
                f += [["Unlocks", spec.get("unlocks", "")], ["Confidence", spec.get("confidence", "")]]
                st = "proposed"
            elif key == "named":
                es = [e[3:] for e in measured_by.get(f"L:{lid}", [])]
                d2 = f"Its measure names `{', '.join(es)}`, which the game does not send yet; find the method it fires in."
                for e in es:
                    f.append(["Named event", e, f"ev:{e}"])
                st = "proposed"
            else:
                d2 = f"No event counts a pass of {n['name']}, and none is proposed yet."
                st = "blind"
            v.add(f"bucket:data/gap/{lid}", "gap", n["name"], box, st=st, d=d2, f=f, ly=None,
                  hl=MEASURABLE[key].split(":")[0])
            v.rel(f"bucket:data/gap/{lid}", "about", f"L:{lid}", reverse=False)
    return {"lens": {f"L:{lid}": MEASURABLE_LABEL[c] for lid, c in cat.items()} |
                    {f"bucket:data/gap/{lid}": MEASURABLE_LABEL[cat[lid]] for lid in gaps_all},
            "events": len(planned_events)}
