"""Team view: who owns what and who is handing what to whom.

team > People (Docs/TEAM.json) > each person: role, owned areas, lanes they own, hand-offs, their approval queue ;
team > Areas (TEAM.json owners, with the paths they cover) ; team > Swim lanes (.claude/skills/swimlanes/lanes.json:
the app-shell sections, the systems, every vessel and game) ; team > Hand-offs (Docs/Handoffs/) ;
team > Approvals (Docs/Approvals/<person>/, the after-the-fact queue) grouped by person and area.
"""
import datetime as _dt
import json
import re

import froglet_atlas as fa


def build(ctx):
    team = ctx.json("Docs/TEAM.json", {})
    lanes = ctx.json(".claude/skills/swimlanes/lanes.json", {})
    v = fa.View("team", "Team", "team", order=70, root_name="The team",
                blurb="People, the areas they own, the swim lanes, hand-offs and the approval queues.",
                kinds={"person": {"label": "Person", "color": "#f39a4f"}, "area": {"label": "Owned area"},
                       "lane": {"label": "Swim lane", "color": "#4fc1c6"}, "handoff": {"label": "Hand-off"},
                       "approval": {"label": "Approval entry"}, "group": {"label": "Group"}},
                status={"core": "#f39a4f", "test": "#a978f2", "open": "#5bd38a", "risky": "#e8452c",
                        "pending": "#f7c948", "discuss": "#a978f2", "approved": "#5bd38a", "resolved": "#6b7280"},
                rels={"owns": "Owns", "owner": "Owner", "code": "Paths", "lanes": "Lanes", "did": "Did",
                      "handoffs": "Hand-offs", "queue": "Approval queue", "by": "By"},
                src=["Docs/TEAM.json", ".claude/skills/swimlanes/lanes.json", "Docs/Handoffs/", "Docs/Approvals/"],
                color="#f39a4f")
    core = set(team.get("core", []))
    v.add("team/people", "group", "People", "team")
    for p in team.get("people", []):
        pid = f"P:{p['name']}"
        v.add(pid, "person", p["name"], "team/people", d=p.get("role"), st="core" if p["name"] in core else None,
              f=[["Also known as", ", ".join(n for n in p.get("names", []) if n != p["name"])],
                 ["Core four", "yes" if p["name"] in core else "no"],
                 ["Confirmed", "yes" if p.get("confirmed") else "no"]], tg=p.get("names", []))
    # owned areas
    v.add("team/areas", "group", "Owned areas", "team",
          d="An owner is who you TELL when you change an area, and whose /approve queue the change goes into.")
    for o in team.get("owners", []):
        aid = f"area:{fa.slug(o['area'])[:60]}"
        who = re.match(r"([A-Za-z0-9]+)", o.get("owner", ""))
        v.add(aid, "area", o["area"], "team/areas", d=o.get("note"),
              f=[["Owner", o.get("owner", "")], ["Said", o.get("said", "")], ["Paths", ", ".join(o.get("paths", []))]],
              who=[f"P:{who.group(1)}"] if who else None)
        if who and f"P:{who.group(1)}" in v.records:
            v.rel(aid, "owner", f"P:{who.group(1)}")
        v.rel(aid, "code", [fa.file_id(p) for p in o.get("paths", [])], reverse=False)
    # swim lanes
    lane_owner = {k: x.get("owner") for k, x in (lanes.get("owners") or {}).items()}
    v.add("team/lanes", "group", "Swim lanes", "team", d="A lane is a vessel, a game, an app-shell section or a "
          "system someone can hold in their head (/swimlanes).")
    for grp, title in (("shell", "App shell"), ("systems", "Systems")):
        gid = v.bucket("team/lanes", grp, title)
        for ln in lanes.get(grp, []):
            lid = f"lane:{ln['key']}"
            v.add(lid, "lane", ln["name"], gid, d=ln.get("note"),
                  f=[["Tokens", ", ".join(ln.get("tokens", []))], ["Paths", ", ".join(ln.get("paths", []))],
                     ["Owner", lane_owner.get(ln["key"]) or "—"], ["Archived", ln.get("archived", "")]],
                  st="archived" if ln.get("archived") else None, tg=ln.get("tokens", []))
            v.rel(lid, "code", [fa.file_id(p) for p in ln.get("paths", [])], reverse=False)
            if lane_owner.get(ln["key"]) and f"P:{lane_owner[ln['key']]}" in v.records:
                v.rel(lid, "owner", f"P:{lane_owner[ln['key']]}")
    vg = v.bucket("team/lanes", "vessels", "Vessels")
    for p in ctx.files("Assets/Resources/ElementalAbilityMaps", "*.asset"):
        name = p.stem
        lid = f"lane:{name.lower()}"
        v.add(lid, "lane", name, vg, x=[f"V:{name}"], f=[["Owner", lane_owner.get(name.lower()) or "—"]])
        if lane_owner.get(name.lower()) and f"P:{lane_owner[name.lower()]}" in v.records:
            v.rel(lid, "owner", f"P:{lane_owner[name.lower()]}")
    gg = v.bucket("team/lanes", "games", "Games")
    # a game lane sits under the element its game teaches (the game's own ModeGenre.cs, as the Games view reads it)
    try:
        import sys
        sys.path.insert(0, str(ctx.repo / "Tools/Analytics/server"))
        import mode_elements
        modes = mode_elements.build().get("modes", {})
    except Exception:  # the reader is optional here: without it the lanes stay in one Games circle
        modes = {}
    for p in ctx.files("Assets/_SO_Assets/Games", "ArcadeGame*.asset"):
        key = p.stem.replace("ArcadeGame", "")
        el = (modes.get(key) or [None])[0]
        parent = v.bucket(gg, f"games/{(el or 'party').lower()}", f"{el} games" if el else "Party games (no element)") \
            if modes else gg
        v.add(f"lane:{key.lower()}", "lane", key, parent, x=[f"G:{key}"],
              f=[["Element", el or "none (Party)"], ["Owner", lane_owner.get(key.lower()) or "—"]])
    # hand-offs
    v.add("team/handoffs", "group", "Hand-offs", "team", d="Heads-ups with a brief, never assignments "
          "(Docs/Handoffs/, /handoff-to-<person>).")
    for p in ctx.files("Docs/Handoffs", "H-*.json"):
        h = json.loads(p.read_text())
        hid = f"handoff:{h['id']}"
        lane = f"lane:{h.get('lane').lower()}" if h.get("lane") else None
        v.add(hid, "handoff", f"{h.get('laneName') or h.get('lane')}: {h.get('by')} → {h.get('to')}", "team/handoffs",
              d=h.get("note"), body=h.get("what"), st=h.get("kind"), path=ctx.rel(p),
              f=[["Kind", h.get("kind", "")], ["On", h.get("on", "")[:10]], ["Branch", h.get("branch", "")],
                 ["PR", str(h.get("pr") or "")]],
              t=[h.get("on", "")[:10]] * 2 if h.get("on") else None,
              who=[f"P:{x}" for x in (h.get("by"), h.get("to")) if x])
        r = v.records[hid].setdefault("r", {})
        if lane:
            r["in"] = [lane]
        if h.get("pr"):
            r["same"] = [f"pr:{h['pr']}"]
        for x in (h.get("by"), h.get("to")):
            if x and f"P:{x}" in v.records:
                v.rel(f"P:{x}", "handoffs", hid, reverse=False)
    # approvals
    v.add("team/approvals", "group", "Approvals", "team", d="Changes to someone's work that went through and wait "
          "for that person's /approve (Docs/Approvals/README.md).")
    queue, waiting = {}, {}
    # an answer is its own file (<id>.<stamp>.reply.json, Tools/Build/approvals.py); the newest one is the entry's status
    answer = {}
    for p in ctx.files("Docs/Approvals", "*.reply.json"):
        try:
            rep = json.loads(p.read_text())
        except ValueError:
            continue
        if rep.get("id") and rep.get("date", "") >= answer.get(rep["id"], {}).get("date", ""):
            answer[rep["id"]] = rep
    for p in ctx.files("Docs/Approvals", "*.json"):
        if p.parent.name == "Approvals" or p.name.endswith(".reply.json"):
            continue
        a = json.loads(p.read_text())
        to = a.get("to") or p.parent.name
        status = (answer.get(a.get("id")) or {}).get("status") or "pending"
        per = v.bucket("team/approvals", f"to/{to}", f"For {to}")
        if status not in ("pending", "discuss"):
            per = v.bucket(per, f"to/{to}/answered", "Answered", d=f"Entries {to} has already answered (approved or "
                           "resolved).")
        area = v.bucket(per, f"to/{to}/{'answered/' if status not in ('pending', 'discuss') else ''}"
                        f"{fa.slug(a.get('area', 'other'))[:50]}", a.get("area", "other"))
        eid = f"approval:{a['id']}"
        v.add(eid, "approval", fa.first_sentences(a.get("summary", ""), 1, 90), area, d=a.get("summary"),
              body=a.get("why"), st="risky" if a.get("risky") and status == "pending" else status, path=ctx.rel(p),
              f=[["Status", status], ["By", a.get("by", "")], ["Date", a.get("date", "")[:10]],
                 ["Branch", a.get("branch", "")],
                 ["PR", str(a.get("pr") or "")]],
              t=[a.get("date", "")[:10]] * 2 if a.get("date") else None,
              who=[f"P:{x}" for x in (a.get("by"), to) if x and re.match(r"^\S+$", x)])
        r = v.records[eid].setdefault("r", {})
        r["code"] = [fa.file_id(x) for x in a.get("paths", [])][:30]
        if a.get("loop"):
            r["loops"] = [f"L:{a['loop']}"]
        if a.get("lane"):
            r["in"] = [f"lane:{a['lane'].lower()}"]
        if status in ("pending", "discuss"):
            queue[f"P:{to}"] = queue.get(f"P:{to}", 0) + 1
            waiting.setdefault(to, []).append((a.get("date", "")[:10], bool(a.get("risky"))))
    # each queue says at far zoom how much waits on its person, since when, and how much is risky; the longest first
    R = v.records
    for to, ws in waiting.items():
        bid = f"bucket:team/to/{to}"
        if bid in R:
            dates = sorted(d for d, _ in ws if d)
            risky = sum(1 for _, rk in ws if rk)
            R[bid]["hl"] = f"{len(ws)} waiting" + (f", oldest {_dt.date.fromisoformat(dates[0]).strftime('%b %-d')}" if dates else "") + (f", {risky} risky" if risky else "")
    if "team/approvals" in R:
        R["team/approvals"]["c"].sort(key=lambda c: -len(waiting.get(c.rsplit("/", 1)[-1], [])))
        R["team/approvals"]["form"] = "rows"
    for pid, n in queue.items():
        if pid in v.records:
            v.records[pid].setdefault("m", {})["queue"] = n
    v.lens_add("approval-queue", "Approval entries", queue, unit="entries")
    v.lens = "approval-queue"
    return v
