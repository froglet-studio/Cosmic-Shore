"""Players view: the six personas and the path each takes through the loops, today and with the Proposed layer.

players > a persona (who, device, drivers, timescale, the challenge) > Now / Proposed > the steps of the journey
(day, minute, the loop it is in, why it moved, the hole it hit) and the fate (the day and reason they leave, or
stay). Reads Docs/LoopAtlas/personas/journeys.json (built by loop_journeys.py) and, when present, the economy
simulation's summary (Docs/LoopAtlas/sim/out/summary.json).
"""
import froglet_atlas as fa

LAYER = {"now": ("Today", None), "prop": ("With the proposals", "x"), "plan": ("Planned", "plan")}


def build(ctx):
    J = ctx.json("Docs/LoopAtlas/personas/journeys.json", {})
    v = fa.View("players", "Players", "players", order=50, root_name="Our players",
                blurb="Six personas walked through the loops: where each is pulled, what they hit, when they leave.",
                kinds={"persona": {"label": "Persona", "color": "#e478c0"}, "journey": {"label": "Journey"},
                       "step": {"label": "Step"}, "fate": {"label": "Fate", "color": "#e8452c"}},
                status={"churn": "#e8452c", "stay": "#5bd38a"},
                rels={"visits": "Loop", "risks": "Hole hit"},
                src=["Docs/LoopAtlas/personas/journeys.json"], color="#e478c0")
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
            days = {}
            for i, s in enumerate(data.get("steps", [])):
                day = s.get("day", 0)
                did = days.get(day)
                if did is None:
                    did = f"{jid}/d{day}"
                    v.add(did, "journey", f"Day {day}", jid, ly=ly)
                    days[day] = did
                loop = s.get("loop")
                sid = f"{jid}/s{i}"
                lname = loop
                v.add(sid, "step", f"{lname}" + (f" ({s.get('via')})" if s.get("via") else ""), did, ly=ly,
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
