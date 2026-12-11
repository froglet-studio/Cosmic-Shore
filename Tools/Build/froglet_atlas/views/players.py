"""Players view: the six personas and the path each takes through the loops, today and with the Proposed layer.

players > a persona (who, device, drivers, timescale, the challenge) > Now / Proposed > the steps of the journey
(day, minute, the loop it is in, why it moved, the hole it hit) and the fate (the day and reason they leave, or
stay). Reads Docs/LoopAtlas/personas/journeys.json (built by loop_journeys.py) and, when present, the economy
simulation's summary (Docs/LoopAtlas/sim/out/summary.json).
"""
import froglet_atlas as fa

LAYER = {"now": ("Today", None), "prop": ("With the proposals", "x"), "plan": ("Planned", "plan")}


def summary(steps, most):
    """The loops a run of steps visits, in order, by their short names: 'social, crew, ratel +2'."""
    seen = []
    for s in steps:
        nm = (s.get("loop") or "").split(".")[-1]
        if nm and nm not in seen:
            seen.append(nm)
    return ", ".join(seen[:most]) + (f" +{len(seen) - most}" if len(seen) > most else "") or "no loop"


def build(ctx):
    J = ctx.json("Docs/LoopAtlas/personas/journeys.json", {})
    v = fa.View("players", "Players", "players", order=50, root_name="Our players",
                blurb="Six personas walked through the loops: where each is pulled, what they hit, when they leave.",
                kinds={"persona": {"label": "Persona", "color": "#e478c0"}, "journey": {"label": "Journey"},
                       "step": {"label": "Step"}, "fate": {"label": "Fate", "color": "#e8452c"}},
                status={"churn": "#e8452c", "stay": "#5bd38a"},
                rels={"visits": "Loop", "risks": "Hole hit"},
                src=["Docs/LoopAtlas/personas/journeys.json"], color="#e478c0")
    v.loops_back = None  # the Loops view sums each persona's steps per loop itself (views/loops.py journeys)
    churn_day, visits = {}, {}
    for p in J.get("personas", []):
        pid = f"persona:{p['id']}"
        ts = p.get("timescale", {})
        v.add(pid, "persona", p["name"], "players", d=p.get("who"), body=p.get("challenge"),
              f=[["Device", p.get("device", "")], ["Drivers", ", ".join(p.get("drivers", []))],
                 ["Sittings a week", "–".join(map(str, ts.get("sittings_week", [])))],
                 ["Minutes a sitting", "–".join(map(str, ts.get("sitting_min", [])))],
                 ["Wins", f"{int(p.get('win', 0) * 100)}%"], ["From", p.get("from", "")]], tg=p.get("drivers", []))
        for lay, data in (p.get("layers") or {}).items():
            name, ly = LAYER.get(lay, (lay, None))
            jid = f"{pid}/{lay}"
            fate = data.get("fate") or {}
            gone = fate.get("day") is not None
            v.add(jid, "journey", name, pid, ly=ly, st="churn" if gone else "stay",
                  d=(f"Leaves on day {fate['day']}: {fate.get('why', '')}" if gone else fate.get("why")) or None,
                  m={"steps": len(data.get("steps", [])), **({"churnDay": fate["day"]} if gone else {})})
            if gone:
                churn_day[jid] = fate["day"]
            steps = data.get("steps", [])
            # a long journey reads week by week; each day and week is named by what happens in it (its loops), so the
            # circle says something before you zoom into its steps
            by_day = {}
            for i, s in enumerate(steps):
                by_day.setdefault(s.get("day", 0), []).append((i, s))
            weekly = len(by_day) > 12
            for day, its in sorted(by_day.items()):
                parent = jid
                if weekly:
                    wk = max(0, day - 1) // 7 + 1
                    parent = f"{jid}/w{wk}"
                    if not v.has(parent):
                        in_week = [s for d2, ss in by_day.items() if max(0, d2 - 1) // 7 + 1 == wk for _, s in ss]
                        v.add(parent, "journey", f"Week {wk} · days {(wk - 1) * 7 + 1}–{wk * 7}", jid, ly=ly,
                              d=f"{len(in_week)} steps on {len({s.get('day') for s in in_week})} days: "
                                + summary(in_week, 4) + ".",
                              m={"steps": len(in_week), "minutes": round(sum(s.get("dur_s") or 0 for s in in_week) / 60)},
                              st="churn" if any(s.get("hole") for s in in_week) else None)
                did = f"{jid}/d{day}"
                v.add(did, "journey", f"Day {day}: {summary([s for _, s in its], 3)}", parent, ly=ly,
                      d=next((s.get("note") for _, s in its if s.get("note")), None),
                      m={"steps": len(its), "minutes": round(sum(s.get("dur_s") or 0 for _, s in its) / 60)},
                      st="churn" if any(s.get("hole") for _, s in its) else None)
                for i, s in its:
                    loop = s.get("loop")
                    sid = f"{jid}/s{i}"
                    v.add(sid, "step", f"{loop}" + (f" ({s.get('via')})" if s.get("via") else ""), did, ly=ly,
                          d=s.get("note"), f=[["Day", str(day)], ["Minute", str(s.get("minute", ""))],
                                              ["Loop", " > ".join(s.get("path", []))], ["Seconds", str(s.get("dur_s", ""))],
                                              ["Hole hit", s.get("hole") or "—"]],
                          st="churn" if s.get("hole") else None)
                    if loop:
                        v.rel(sid, "visits", f"L:{loop}", reverse=False)
                        visits[f"L:{loop}"] = visits.get(f"L:{loop}", 0) + 1
            if gone:
                v.add(f"{jid}/fate", "fate", f"Leaves, day {fate['day']}", jid, d=fate.get("why"), ly=ly, st="churn")
    v.lens_add("churn-day", "Day they leave", churn_day, unit="day", rollup="min")
    v.lens_add("journey-visits", "Journey steps in this loop", visits, unit="steps",
               src="personas/journeys.json (both layers)")
    v.lens = "churn-day"
    return v
