"""Tasks view: the team's project management (what used to be Notion's Jog Builds Table) as a tree you zoom into.

tasks > Open work (by jog, the current jog first; then Not in a jog) > status > each open task ; tasks > Finished
(Done and Closed, by jog) ; tasks > Team calls (the calls whose notes were triaged into tasks, newest first). A task
relates to the people it is assigned to (`owner` -> `P:`), to the atlas things it is about (`worksOn`, `work` back: vessels, loops,
game modes named in it, found by name at import or set on the Tasks page) and to the call it came from.

Reads only the committed snapshot Docs/LoopAtlas/views-in/tasks/tasks.json (Tools/Build/froglet_atlas/fetch_tasks.py).
The live tasks, which change by the minute, are on the Tasks page (tasks.html, the atlas database's `tasks`): this view
is the copy the daily steward run folds back in. Where task data lives: Docs/LoopAtlas/TASKS.md.

Lens `open-tasks`: open tasks about each atlas thing (a vessel with many open tasks shows hot on every view).
"""
import collections
import re
import json

import froglet_atlas as fa

STATUS_COLORS = {"Known": "#9aa7b8", "Open": "#58b4f0", "In Frogress": "#a978f2", "Paused": "#f7c948",
                 "Test": "#f39a4f", "Done": "#5bd38a", "Closed": "#6b7280"}
PRIORITY_WORD = {"0 - Critical": "critical", "1 - High": "high", "2 - Low": "low"}


def jog_headline(ts: list, by_status: dict, is_open: bool) -> str:
    """What a jog holds at a glance: '12 open: 5 In progress, 4 Not started. 2 critical. Mostly Garrett and Yash.'"""
    parts = ", ".join(f"{len(v)} {k}" for k, v in sorted(by_status.items(), key=lambda kv: -len(kv[1]))[:3])
    out = f"{len(ts)} {'open' if is_open else 'finished'}: {parts}."
    crit = sum(1 for t in ts if t.get("priority") == "0 - Critical")
    if crit and is_open:
        out += f" {crit} critical."
    who = collections.Counter(p for t in ts for p in t.get("who", []))
    if who:
        names = [w for w, _ in who.most_common(2)]
        out += f" {'Mostly ' if len(who) > 2 else 'With '}{' and '.join(names)}."
    return out


def jog_rank(meta_jogs: list) -> dict:
    return {j["id"]: i for i, j in enumerate(meta_jogs)}


def current_jog(tasks: list, order: dict) -> str | None:
    """The jog most recently given to an open task: what the team is in now."""
    dated = [(t.get("at", ""), t["jog"]) for t in tasks if t.get("jog") and t["jog"] in order
             and order[t["jog"]] < 16 and t.get("status") not in ("Done", "Closed")]
    return max(dated)[1] if dated else None


def build(ctx):
    f = ctx.snapshot("tasks") / "tasks.json"
    v = fa.View("tasks", "Tasks", "tasks", order=13, root_name="The team's tasks", root_kind="root",
                blurb="Every task the team tracks (imported from Notion's Jog Builds Table, now kept in the atlas), "
                      "by jog and status, with who it is assigned to and what in the game it is about. Edit them on "
                      "the Tasks page.",
                kinds={"task": {"label": "Task", "color": "#58b4f0"}, "jog": {"label": "Jog", "color": "#f7c948"},
                       "group": {"label": "Group"}, "call": {"label": "Team call", "color": "#e478c0"}},
                status={**STATUS_COLORS, "critical": "#e8452c", "open": "#e478c0", "done": "#5bd38a"},
                rels={"owner": "Assigned to", "worksOn": "About", "in": "From the call", "holds": "Tasks"},
                lens="open-tasks", src=["Docs/LoopAtlas/views-in/tasks/tasks.json", "Docs/LoopAtlas/TASKS.md"],
                color="#58b4f0")
    if not f.exists():
        return v
    snap = json.loads(f.read_text(encoding="utf-8"))
    tasks, calls = snap.get("tasks", []), snap.get("calls", [])
    order = jog_rank(snap.get("jogs", []))
    st_open = {s["id"]: s.get("open", True) for s in snap.get("statuses", [])}
    team = {p.get("name") for p in (ctx.json("Docs/TEAM.json", default={}) or {}).get("people", [])}
    team |= {"Garrett", "Caleb", "Shombith", "Yash"}
    cur = current_jog(tasks, order)
    rec_root = v.get("tasks")
    rec_root["d"] = (f"{sum(1 for t in tasks if st_open.get(t.get('status'), True))} open tasks of {len(tasks)}. "
                     f"Current jog: {cur or 'none set'}. Imported from Notion on {snap.get('imported', '?')}; "
                     f"snapshot of {snap.get('updated', '?')}.")
    rec_root["url"] = "tasks.html"
    openb = v.bucket("tasks", "open", "Open work", d="Tasks not yet Done or Closed, by jog: the current jog first, then "
                                                     "the jogs after it, older jogs, and work not planned into a jog.", form="rows")
    doneb = v.bucket("tasks", "finished", "Finished", d="Done and Closed tasks, by the jog they finished in.", form="rows")
    callb = v.bucket("tasks", "calls", "Team calls", d="Calls whose notes were triaged into tasks (Jake's notes "
                                                       "inbox): each call's tasks and the lines still to act on.")

    def jog_sort(j):
        if j == cur:
            return (-1, 0)
        return (0 if j in order else 1, -(order.get(j, -1)))

    groups = collections.defaultdict(list)
    for t in tasks:
        is_open = st_open.get(t.get("status"), True)
        groups[(is_open, t.get("jog") or "")].append(t)
    open_about = collections.Counter()
    for (is_open, jog), ts in sorted(groups.items(), key=lambda kv: (not kv[0][0], jog_sort(kv[0][1]))):
        parent = openb if is_open else doneb
        name = re.sub(r"^(Q\d)J(\d)$", r"\1 J\2", jog) if jog else "Not in a jog"
        by_status = collections.defaultdict(list)
        for t in ts:
            by_status[t.get("status") or "Known"].append(t)
        about = next((j.get("is") for j in snap.get("jogs", []) if j["id"] == jog), None)
        jid = v.bucket(parent, ("o/" if is_open else "f/") + (jog or "none").replace(" ", ""),
                       name + (" (current)" if jog == cur and is_open else ""), k="jog",
                       hl=jog_headline(ts, by_status, is_open),
                       d=" ".join(x for x in (jog_headline(ts, by_status, is_open), about) if x),
                       m={"tasks": len(ts)}, form="rows" if len(by_status) > 1 else None)
        for st in [s["id"] for s in snap.get("statuses", [])] + sorted(set(by_status) - set(STATUS_COLORS)):
            if st not in by_status:
                continue
            holder = jid if len(by_status) == 1 else v.bucket(jid, f"{jid.split('/', 1)[1]}/{st.replace(' ', '')}",
                                                              f"{st} ({len(by_status[st])})", st=st)
            for t in sorted(by_status[st], key=lambda t: (t.get("priority") or "9", -(t.get("n") or 0))):
                tid = f"pm:{t['id']}"
                facts = [["Status", t.get("status", "")]]
                for label, key in (("Priority", "priority"), ("Jog", "jog"), ("Category", "cat"), ("Type", "type"),
                                   ("Froglet", "froglet")):
                    if t.get(key):
                        facts.append([label, t[key]])
                if t.get("who"):
                    facts.append(["Assigned to", ", ".join(t["who"])])
                if t.get("by"):
                    facts.append(["Reported by", t["by"]])
                if t.get("due"):
                    facts.append(["Dates", " to ".join(t["due"])])
                if t.get("src"):
                    facts.append(["Notion (archive)", t["src"]])
                at = (t.get("at") or "")[:10]
                v.add(tid, "task", t["title"], holder, d=t.get("note"), f=facts,
                      st="critical" if t.get("priority") == "0 - Critical" and is_open else t.get("status"),
                      who=[f"P:{p}" for p in t.get("who", []) if p in team] or None, t=[at, at] if at else None,
                      tg=[t["id"], t.get("cat") or "", t.get("type") or "", t.get("jog") or ""],
                      m={"open": 1 if is_open else 0}, url=t.get("src"),
                      src="snapshot:tasks/tasks.json")
                owners = [f"P:{p}" for p in t.get("who", []) if p in team]
                if owners:
                    v.rel(tid, "owner", owners)
                if t.get("x"):
                    v.rel(tid, "worksOn", t["x"])
                    if is_open:
                        for x in t["x"]:
                            open_about[x] += 1
    call_ids = set()
    for c in sorted(calls, key=lambda c: c.get("date", ""), reverse=True):
        cid = c["id"] if c["id"].startswith("call:") else f"call:{c['id']}"  # calls added on the page keep their db id
        if not fa.ID_RE.match(cid):
            continue
        call_ids.add(cid)
        cnt = c.get("counts") or {}
        facts = [["Date", c.get("date", "")]]
        if c.get("speakers"):
            facts.append(["Speakers", ", ".join(c["speakers"])])
        left = sum(cnt.get(k, 0) for k in ("task", "send", "doc"))
        facts.append(["Lines to act on", str(left)])
        facts.append(["Addressed / ignored", f"{cnt.get('addressed', 0)} / {cnt.get('ignore', 0)}"])
        d = c.get("date", "")
        v.add(cid, "call", f"{d} {c.get('title', 'Team call')}", callb, f=facts, t=[d, d] if d else None,
              st="open" if left else "done", m={"to act on": left}, src="snapshot:tasks/tasks.json")
    for t in tasks:
        c = t.get("call") or ""
        c = c if c.startswith("call:") else f"call:{c}"
        if c in call_ids:
            v.rel(f"pm:{t['id']}", "in", c)
    v.lens_add("open-tasks", "Open tasks about it", dict(open_about), unit="tasks",
               src="Docs/LoopAtlas/views-in/tasks/tasks.json")
    return v
