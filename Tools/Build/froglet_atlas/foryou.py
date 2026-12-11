"""For you: the atlas as the place you start your day. Per person, what needs them and what changed since yesterday.

A post-build pass (VIEWS.md 4.1), run after Insights and Worked on, because it reads what every other view made: the
Team view's approval entries, hand-offs, owned areas and lanes; the Tasks view's tasks; the Insights view's findings;
the People view's `builtGames` / `builtVessels` / `builtOther`; and the history snapshot's pull requests
(views-in/history, via views/_history.py). It writes the For you view and nothing else; it reads only committed files
and the other views, never the network.

foryou > one card per person (`fy:person/<Name>`: the core four first, then everyone else with something waiting)
       > What changed since <day> (`fy:changed`) > the kind of thing changed (vessels, games, the atlas, ...) > each
         thing changed (`fy:changed/<lane>`: one readable sentence per merged pull request)

A person's card is a short brief (what waits for them, in sentences) and relation boxes that hold the real nodes, so
one click lands on the real card in the view that owns it:

  approve   changes to their work still waiting for their /approve (Docs/Approvals/<Name>/, no answer or "discuss"),
            in the /approve queue's order (Tools/Build/approvals.py `queue_key`: loop impact first, then risky merges)
  tasks     open tasks assigned to them, in progress and critical first (Tasks view)
  review    open pull requests they wrote or are asked to review (history snapshot)
  handoffs  hand-offs to them from the last three weeks, unread first (Docs/Handoffs/)
  insights  insights that flag an area, lane, vessel or game they own, or them (Insights view)
  ideas     their ideas and requests still waiting for a decision (model/items.yaml Proposed items they sparked, tasks
            they filed that nobody has taken up)
  changed   what changed since yesterday, the things in their areas first
  areas     what they worked on most (Worked on), and `owns`: the areas and lanes they own

Each item of approve, tasks, review, handoffs, ideas and changed notes when it changed (`rn`: "2026-12-10T14:02 · loop
impact 12"), so the page can mark what is new since this browser last showed the card ("since you last looked").

Nothing here is new to the map: every item is already on another view (Team, Tasks, Insights, People, Time). The page
opens on the signed-in person's card when no link names a view (page/froglet.template.html, `landForYou`).
"""
from __future__ import annotations

import collections
import datetime as _dt
import importlib.util
import json
import re

import froglet_atlas as fa

VIEW = "foryou"
MAX = {"approve": 25, "tasks": 15, "review": 15, "handoffs": 10, "insights": 12, "ideas": 10, "changed": 12,
       "areas": 12, "owns": 12}
STATUS_RANK = {"In Frogress": 0, "Test": 1, "Open": 2, "Paused": 3, "Known": 4}
KIND_GROUP = {"vessel": ("vessels", "Vessels"), "game": ("games", "Games"),
              "shell": ("shell", "The app around the game"), "system": ("systems", "Systems and tools")}
ATLAS_LANES = {"loop-atlas"}
# boxes whose items carry when they changed (`rn`: "2026-12-10T14:02 · loop impact 12"): the page marks those newer
# than this browser's last look at the card with a dot and counts them under the name
NOTED = ("approve", "tasks", "review", "handoffs", "ideas", "changed")
CC = re.compile(r"^\s*([A-Za-z]+)(\(([^)]*)\))?!?:\s*")


def _plural(n: int, one: str, many: str | None = None) -> str:
    return f"{n} {one if n == 1 else (many or one + 's')}"


def _sentence(title: str) -> str:
    """A pull request title as a sentence: 'feat(stoat): ring hop' -> 'Ring hop.'"""
    t = CC.sub("", title or "").strip()
    if not t:
        return ""
    t = t[0].upper() + t[1:]
    return t if t[-1] in ".!?" else t + "."


def _scope(title: str) -> str | None:
    m = CC.match(title or "")
    return m.group(3) if m and m.group(3) else None


def _short(text: str, n: int = 100) -> str:
    """At most n characters, cut at a word, with an ellipsis when cut."""
    t = re.sub(r"\s+", " ", text or "").strip()
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(" ,;:(") + "…"


def _day(d: str) -> str:
    try:
        return _dt.date.fromisoformat(d[:10]).strftime("%a %d %b").replace(" 0", " ")
    except ValueError:
        return d


def _roster(ctx) -> tuple[list[str], set[str]]:
    team = ctx.json("Docs/TEAM.json", default={}) or {}
    acc = ctx.yaml("Docs/LoopAtlas/model/access.yaml", default={}) or {}
    core = list(team.get("core") or [])
    names = list(core)
    for p in (acc.get("people") or []) + [q for q in team.get("people") or [] if not q.get("bot")]:
        n = p.get("name")
        if n and n not in names:
            names.append(n)
    return names, set(core)


def _approvals(ctx) -> dict[str, list[dict]]:
    """Open entries per person: no answer yet, or the newest answer is 'discuss' (Tools/Build/approvals.py)."""
    entries, replies = {}, collections.defaultdict(list)
    for p in ctx.files("Docs/Approvals", "*.json"):
        if p.parent.name == "Approvals":
            continue
        try:
            a = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        if p.name.endswith(".reply.json"):
            replies[a.get("id")].append(a)
        elif a.get("id"):
            a.setdefault("to", p.parent.name)
            entries[a["id"]] = a
    out = collections.defaultdict(list)
    ap, el, board = _approvals_tool(ctx)
    for eid, a in entries.items():
        rs = sorted(replies.get(eid, []), key=lambda r: r.get("date", ""))
        status = rs[-1].get("status") if rs else "pending"
        if status in ("pending", "discuss"):
            e = dict(a, status=status)
            if ap and board:
                try:
                    e["loopImpact"], e["loopRework"] = ap.loop_impact(e, el, board)
                except Exception:  # noqa: BLE001  a reader: an entry it cannot score still lists
                    e["loopImpact"], e["loopRework"] = 0, []
            out[a["to"]].append(e)
    for lst in out.values():  # the /approve queue's own order (approvals.queue_key): loop impact first
        lst.sort(key=ap.queue_key if ap else
                 lambda a: (not a.get("risky"), a.get("status") != "discuss", a.get("date", "")))
    return out


def _approvals_tool(ctx):
    """(Tools/Build/approvals.py, elemental_loop, its board), to rank approvals by loop impact the way /approve does;
    Nones when it cannot be read (the queue still lists, risky first)."""
    path = ctx.path("Tools/Build/approvals.py")
    if not path.exists():
        return None, None, None
    try:
        spec = importlib.util.spec_from_file_location("froglet_atlas_approvals", path)
        ap = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ap)
        el, board = ap.loop_board(str(ctx.repo))
        return ap, el, board
    except Exception:  # noqa: BLE001
        return None, None, None


def _when(ts) -> str:
    """A time as the card's note writes it, minutes in UTC ('2026-12-10T14:02'), or '' (the page reads it)."""
    t = str(ts or "").strip().replace(" ", "T")
    return t[:16] if re.match(r"\d{4}-\d\d-\d\d", t) else ""


def _handoffs(ctx, today: str) -> dict[str, list[dict]]:
    seen = {p.name.split(".")[0] for p in ctx.files("Docs/Handoffs", "*.seen.json")}
    cut = (_dt.date.fromisoformat(today) - _dt.timedelta(days=21)).isoformat()
    out = collections.defaultdict(list)
    for p in ctx.files("Docs/Handoffs", "H-*.json"):
        if p.name.count(".") > 1:
            continue
        try:
            h = json.loads(p.read_text())
        except (OSError, ValueError):
            continue
        if h.get("to") and (h.get("on") or "")[:10] >= cut:
            out[h["to"]].append(dict(h, seen=h.get("id") in seen))
    for lst in out.values():
        lst.sort(key=lambda h: (h["seen"], [-ord(c) for c in h.get("on", "")]))
    return out


def _tasks(ctx, today: str) -> tuple[dict, dict, str | None]:
    """Open tasks per assignee (critical, in progress and the current jog first), the requests each person filed that
    nobody has taken up in the last 60 days, and the current jog (the Tasks view's rule: views/tasks.py)."""
    snap = ctx.json("Docs/LoopAtlas/views-in/tasks/tasks.json", default={}) or {}
    open_ = {s["id"] for s in snap.get("statuses") or [] if s.get("open")}
    order = {j["id"]: i for i, j in enumerate(snap.get("jogs") or [])}
    dated = [(t.get("at", ""), t["jog"]) for t in snap.get("tasks") or [] if t.get("jog") in order
             and order[t["jog"]] < 16 and t.get("status") in open_]
    cur = max(dated)[1] if dated else None
    cut = (_dt.date.fromisoformat(today) - _dt.timedelta(days=60)).isoformat()
    mine, asked = collections.defaultdict(list), collections.defaultdict(list)
    for t in snap.get("tasks") or []:
        if t.get("status") not in open_:
            continue
        for p in t.get("who") or []:
            mine[p].append(t)
        if t.get("status") == "Known" and t.get("by") and t["by"] not in (t.get("who") or []) \
                and (t.get("at") or "")[:10] >= cut:
            asked[t["by"]].append(t)
    for lst in mine.values():
        lst.sort(key=lambda t: (t.get("priority") != "0 - Critical", t["status"] != "In Frogress", t.get("jog") != cur,
                                STATUS_RANK.get(t["status"], 9), t.get("priority") or "9",
                                [-ord(c) for c in t.get("at", "")]))
    for lst in asked.values():
        lst.sort(key=lambda t: t.get("at", ""), reverse=True)
    return mine, asked, cur


def _ideas(ctx, names: list[str]) -> dict[str, list[str]]:
    items = (ctx.yaml("Docs/LoopAtlas/model/items.yaml", default={}) or {}).get("items") or []
    out = collections.defaultdict(list)
    for it in items:
        if it.get("in") not in ("x", "prop"):
            continue
        src = " ".join(it.get("src") or [])
        for n in names:
            if re.search(rf"\b{re.escape(n)}\b", src):
                out[n].append(f"I:{it['id']}")
                break
    return out


def _owned(byid: dict) -> dict[str, dict]:
    """Per person: ids they own (areas, lanes and their twins) and the paths of their areas."""
    out = collections.defaultdict(lambda: {"ids": set(), "paths": [], "lanes": set(), "show": []})
    tv = byid.get("team")
    if not tv:
        return out
    for id, r in tv.records.items():
        if not id.startswith(("area:", "lane:")):
            continue
        for who in (r.get("r") or {}).get("owner", []):
            o = out[who[2:]]
            o["ids"].add(id)
            o["ids"].update(r.get("x") or [])
            o["show"].append(id)
            if id.startswith("lane:"):
                o["lanes"].add(id[5:])
            for c in (r.get("r") or {}).get("code", []):
                o["paths"].append(c.split(":", 1)[1].rstrip("/") + "/")
    return out


def _mine(flag: str, own: dict) -> bool:
    if flag in own["ids"]:
        return True
    if flag[:2] in ("f:", "d:", "s:"):
        path = flag[2:].split("#")[0]
        return any(path.startswith(p) or path + "/" == p for p in own["paths"])
    return False


def _changes(views_by: dict, hist: dict | None) -> tuple[list[dict], str]:
    """Merged pull requests since yesterday (widened to three days when fewer than eight), by the thing changed."""
    if not hist:
        return [], ""
    h = hist["history"]
    of = ((hist.get("snapshot") or {}).get("of") or h.get("built") or fa.now_iso())[:10]
    day0 = _dt.date.fromisoformat(of)
    prs = [p for p in h.get("prs") or [] if p.get("merged")]
    since = (day0 - _dt.timedelta(days=1)).isoformat()
    got = [p for p in prs if p["merged"][:10] >= since]
    if len(got) < 8:
        since = (day0 - _dt.timedelta(days=3)).isoformat()
        got = [p for p in prs if p["merged"][:10] >= since]
    lanes = h.get("lanes") or {}
    tv = views_by.get("team")
    subjects: dict[str, dict] = {}
    for p in sorted(got, key=lambda p: (p["merged"], p["n"])):
        keys = [l for l in p.get("lanes") or [] if l in lanes] or [_scope(p["title"]) or "other"]
        key = next((k for k in keys if k not in ATLAS_LANES), keys[0]) if len(keys) > 1 else keys[0]
        if any(k in ATLAS_LANES for k in keys) and re.search(r"atlas", p["title"], re.I):
            key = "loop-atlas"
        s = subjects.setdefault(key, {"key": key, "prs": [], "lanes": set()})
        s["prs"].append(p)
        s["lanes"].update(keys)
    for s in subjects.values():
        key = s["key"]
        lane = tv.records.get(f"lane:{key}") if tv else None
        kind = (lanes.get(key) or {}).get("kind")
        if key in ATLAS_LANES:
            s["group"], s["gname"], s["name"] = "atlas", "The atlas", "The Froglet Atlas"
        elif kind in KIND_GROUP:
            s["group"], s["gname"] = KIND_GROUP[kind]
            s["name"] = lane["n"] if lane else key.replace("-", " ").capitalize()
        else:
            s["group"], s["gname"] = "other", "Everything else"
            s["name"] = key.replace("-", " ").capitalize() if key != "other" else "Other changes"
        s["about"] = ([x for x in (lane.get("x") or [])] or [f"lane:{key}"]) if lane else []
    return list(subjects.values()), since


def apply(views: list, xref: dict, ctx: fa.Ctx | None = None) -> fa.View:
    """Build the For you view from the other views, add it to `views` and its ids to `xref`. Returns the view."""
    ctx = ctx or fa.Ctx()
    views[:] = [v for v in views if v.id != VIEW]
    byid = {v.id: v for v in views}
    try:
        from froglet_atlas.views import _history  # noqa: PLC0415
        hist = _history.load(ctx)
    except Exception:  # noqa: BLE001  a build without history still gets everything else
        hist = None
    today = ((hist or {}).get("snapshot") or {}).get("of", "")[:10] or fa.now_iso()[:10]
    names, core = _roster(ctx)
    approvals, handoffs = _approvals(ctx), _handoffs(ctx, today)
    tasks, asked, cur_jog = _tasks(ctx, today)
    ideas = _ideas(ctx, names)
    owned = _owned(byid)
    held = set(xref)

    v = fa.View(VIEW, "For you", VIEW, order=1, root_name="For you",
                blurb="Start here: what needs you and what changed since yesterday. Signed in, the atlas opens on your "
                      "card; otherwise pick your name.",
                kinds={"person": {"label": "Your day", "color": "#f39a4f"},
                       "group": {"label": "Group", "color": "#7f8fa6"},
                       "change": {"label": "What changed", "color": "#5bd38a"}},
                status={"waiting": "#f39a4f", "clear": "#5bd38a"},
                rels={"approve": "Changes to your work to answer", "tasks": "Tasks assigned to you",
                      "review": "Pull requests to review or finish", "handoffs": "Handed to you",
                      "insights": "Insights in your areas", "ideas": "Your ideas waiting for a decision",
                      "changed": "Changed since yesterday", "areas": "What you worked on most",
                      "owns": "Areas and lanes you own", "prs": "Pull requests", "about": "About"},
                src=["Docs/Approvals/", "Docs/Handoffs/", "Docs/LoopAtlas/views-in/tasks/tasks.json",
                     "Docs/LoopAtlas/views-in/history/", "Docs/TEAM.json", "Docs/LoopAtlas/model/access.yaml",
                     "Docs/LoopAtlas/model/items.yaml", "every other view"], color="#f39a4f")
    root = v.records[VIEW]
    root["d"] = ("What needs each person on the team today, and what changed since yesterday. Every item is the real "
                 "card from the view that owns it: one click opens it there. Signed in to claude.ai, the atlas opens "
                 "here on your own card.")

    # what changed: one container per kind of thing, one card per thing, one sentence per pull request
    subjects, since = _changes(byid, hist)
    if subjects:
        total = sum(len(s["prs"]) for s in subjects)
        groups = collections.defaultdict(list)
        for s in subjects:
            groups[(s["group"], s["gname"])].append(s)
        order = sorted(groups, key=lambda g: (g[0] == "other", -sum(len(s["prs"]) for s in groups[g])))
        top = ", ".join(f"{g[1].lower() if g[0] != 'atlas' else 'the atlas'} {sum(len(s['prs']) for s in groups[g])}"
                        for g in order[:4])
        v.add("fy:changed", "group", f"What changed since {_day(since)}", VIEW, form="rows",
              hl=f"{_plural(total, 'pull request')} merged: {top}",
              d=f"{_plural(total, 'pull request')} merged into bleeding-edge since {_day(since)} (the history snapshot "
                f"of {today}), by what they changed: {top}. Each card says in sentences what changed in one thing.",
              f=[[g[1], str(sum(len(s["prs"]) for s in groups[g]))] for g in order], m={"merged": total})
        for g in order:
            ss = sorted(groups[g], key=lambda s: -len(s["prs"]))
            n = sum(len(s["prs"]) for s in ss)
            gid = f"fy:changed/{g[0]}"
            v.add(gid, "group", g[1], "fy:changed", hl=f"{_plural(n, 'change')}: " + ", ".join(
                f"{s['name']} {len(s['prs'])}" for s in ss[:4]) + (f", +{len(ss) - 4} more" if len(ss) > 4 else ""),
                  d=f"{_plural(n, 'pull request')} merged since {_day(since)} changed " + ", ".join(
                      f"**{s['name']}** ({len(s['prs'])})" for s in ss) + ".", m={"merged": n})
            for s in ss:
                lines = [f"{_sentence(p['title'])} (#{p['n']}, {p.get('author', '?')}, {_day(p['merged'])})"
                         for p in reversed(s["prs"])]
                who = collections.Counter(p.get("author") for p in s["prs"] if p.get("author"))
                sid = f"fy:changed/{s['key']}"
                v.add(sid, "change", s["name"], gid, d=" ".join(lines[:6]) + (
                    f" And {len(lines) - 6} more." if len(lines) > 6 else ""),
                      hl=_plural(len(s["prs"]), "change"), body="\n".join(lines) if len(lines) > 6 else None,
                      who=[f"P:{w}" for w, _ in who.most_common(3)], m={"merged": len(s["prs"])},
                      t=[s["prs"][0]["merged"][:10], s["prs"][-1]["merged"][:10]], tg=sorted(s["lanes"]),
                      f=[["Merged", str(len(s["prs"]))], ["By", ", ".join(w for w, _ in who.most_common(4))]],
                      src="Docs/LoopAtlas/views-in/history/")
                v.rel(sid, "prs", [f"pr:{p['n']}" for p in reversed(s["prs"])], reverse=False)
                if s["about"]:
                    v.rel(sid, "about", s["about"], reverse=False)

    # one card per person
    pv = byid.get("people")
    iv = byid.get("insights")
    open_prs = [p for p in ((hist or {}).get("history") or {}).get("prs") or [] if p.get("state") == "open"]
    cards = []
    for name in names:
        own = owned[name]
        own["ids"].add(f"P:{name}")
        R: dict[str, list] = {}
        W: dict[str, str] = {}  # when each item changed, for the page's "since you last looked" (rn notes)
        for a in approvals.get(name, []):
            imp = a.get("loopImpact") or 0
            W[f"approval:{a['id']}"] = " · ".join(x for x in (_when(a.get("date")), f"loop impact {imp}" if imp else "",
                                                               "risky merge" if a.get("risky") else "") if x)
        for t in tasks.get(name, []) + asked.get(name, []):
            W[f"pm:{t['id']}"] = _when(t.get("at"))
        for h in handoffs.get(name, []):
            W[f"handoff:{h['id']}"] = _when(h.get("on"))
        for s in subjects:
            W[f"fy:changed/{s['key']}"] = _when(s["prs"][-1].get("merged"))
        R["approve"] = [f"approval:{a['id']}" for a in approvals.get(name, [])]
        R["tasks"] = [f"pm:{t['id']}" for t in tasks.get(name, [])]
        # asked to review first, then their own; newest first in each
        mine_prs = sorted((p for p in open_prs if p.get("author") == name or p.get("requested") == name
                           or name in (p.get("reviewers") or [])), key=lambda p: p.get("created", ""), reverse=True)
        mine_prs.sort(key=lambda p: p.get("author") == name)
        R["review"] = [f"pr:{p['n']}" for p in mine_prs]
        for p in mine_prs:
            W[f"pr:{p['n']}"] = _when(p.get("updated") or p.get("created"))
        R["handoffs"] = [f"handoff:{h['id']}" for h in handoffs.get(name, [])]
        ins = []
        if iv:
            for id, r in iv.records.items():
                if r.get("k") != "insight":
                    continue
                flags = (r.get("r") or {}).get("flags", [])
                if len(flags) <= 20 and any(_mine(f, own) for f in flags):
                    ins.append((-(r.get("m") or {}).get("severity", 1), id))
        R["insights"] = [i for _, i in sorted(ins)]
        R["ideas"] = ideas.get(name, []) + [f"pm:{t['id']}" for t in asked.get(name, [])]
        pr = pv.records.get(f"P:{name}") if pv else None
        built = []
        for rel in ("builtGames", "builtVessels", "builtOther"):
            ids, notes = ((pr or {}).get("r") or {}).get(rel, []), ((pr or {}).get("rn") or {}).get(rel, [])
            for i, id in enumerate(ids):
                m = re.match(r"([\d,.]+)", notes[i] if i < len(notes) else "")
                built.append((-float(m.group(1).replace(",", "")) if m else 0, id))
        R["areas"] = [id for _, id in sorted(built)]
        R["owns"] = list(dict.fromkeys(own["show"]))
        mine_lanes = own["lanes"] | {l for l, x in (((hist or {}).get("history") or {}).get("lanes") or {}).items()
                                     if (x.get("by") or {}).get(name, 0) >= 5}
        ch = sorted(subjects, key=lambda s: (not (s["lanes"] & mine_lanes), -len(s["prs"])))
        R["changed"] = [f"fy:changed/{s['key']}" for s in ch]
        mine_changes = [s for s in subjects if s["lanes"] & mine_lanes]
        n = {k: len(x) for k, x in R.items()}
        waiting = n["approve"] + n["tasks"] + n["review"] + n["handoffs"] + n["insights"] + n["ideas"]
        if not waiting and not built and name not in core:
            continue
        # the brief: what waits, in sentences, biggest first
        bits = []
        if n["approve"]:
            ap = approvals[name]
            risky, disc = sum(1 for a in ap if a.get("risky")), sum(1 for a in ap if a["status"] == "discuss")
            extra = ", ".join(x for x in (f"{risky} risky" if risky else "", f"{disc} you marked to discuss"
                                          if disc else "") if x)
            bits.append(f"**{_plural(n['approve'], 'change')} to your work** wait for your answer on /approve"
                        + (f" ({extra})" if extra else "") + ".")
        if n["tasks"]:
            ts = tasks[name]
            crit = sum(1 for t in ts if t.get("priority") == "0 - Critical")
            prog = sum(1 for t in ts if t["status"] == "In Frogress")
            in_jog = sum(1 for t in ts if cur_jog and t.get("jog") == cur_jog)
            extra = ", ".join(x for x in (f"{crit} critical" if crit else "", f"{prog} in progress" if prog else "",
                                          f"{in_jog} in the current jog, {cur_jog}" if in_jog else "") if x)
            bits.append(f"**{_plural(n['tasks'], 'open task')}** {'is' if n['tasks'] == 1 else 'are'} assigned to "
                        f"you" + (f" ({extra})" if extra else "") + f"; first on the list: {ts[0]['title'].strip()}.")
        if n["review"]:
            yours = sum(1 for p in mine_prs if p.get("author") == name)
            bits.append(f"**{_plural(n['review'], 'open pull request')}**: "
                        + ", ".join(x for x in (f"{n['review'] - yours} asking for your review" if n['review'] - yours
                                                else "", f"{yours} of yours still open" if yours else "") if x) + ".")
        if n["handoffs"]:
            new = sum(1 for h in handoffs[name] if not h["seen"])
            bits.append(f"**{_plural(n['handoffs'], 'hand-off')}** came to you in the last three weeks"
                        + (f", {new} not read yet" if new else "") + ".")
        if n["insights"]:
            bits.append(f"**{_plural(n['insights'], 'insight')}** flag{'s' if n['insights'] == 1 else ''} an area, "
                        f"lane, vessel or game you own.")
        if n["ideas"]:
            bits.append(f"**{_plural(n['ideas'], 'idea or request', 'ideas and requests')} you made** still wait "
                        f"for a decision.")
        if not waiting:
            bits.append("Nothing waits for you today.")
        if subjects:
            total = sum(len(s["prs"]) for s in subjects)
            bits.append(f"Since {_day(since)}, {_plural(total, 'pull request')} merged"
                        + (f", {len(mine_changes)} of the things changed are in your areas ("
                           + ", ".join(s["name"] for s in mine_changes[:4]) + ")" if mine_changes else "") + ".")
        hl = " · ".join(x for x in (f"{n['approve']} to answer" if n["approve"] else "",
                                     f"{n['tasks']} tasks" if n["tasks"] else "",
                                     f"{n['review']} PRs" if n["review"] else "",
                                     f"{n['handoffs']} hand-offs" if n["handoffs"] else "",
                                     f"{n['insights']} insights" if n["insights"] else "") if x) or "nothing waiting"
        pid = f"fy:person/{name}"
        facts = [[label, str(n[k])] for k, label in (("approve", "Changes to answer"), ("tasks", "Open tasks"),
                                                     ("review", "Open pull requests"), ("handoffs", "Hand-offs"),
                                                     ("insights", "Insights in your areas"),
                                                     ("ideas", "Ideas waiting")) if n[k]]
        if n["approve"] and approvals[name][0].get("loopImpact"):
            top = approvals[name][0]
            hit = sum(1 for a in approvals[name] if a.get("loopImpact"))
            bits.insert(1, f"{_plural(hit, 'of them touches', 'of them touch')} a vessel the elemental loop is building "
                           f"on, listed first: answer **{_short(top.get('summary') or top['id'])}** first (loop "
                           f"impact {top['loopImpact']}, the loop work a late \"this is wrong\" would send back).")
        cards.append((name not in core, names.index(name) if name in core else -waiting, pid, name, dict(
            d=" ".join(bits), hl=hl, f=facts, st="waiting" if waiting else "clear", x=[f"P:{name}"],
            w=3 if name in core else 1.5, tg=[name, "for you", "my day", "inbox"]), R, W))
    for _, _, pid, name, fields, R, W in sorted(cards, key=lambda c: c[:4]):
        v.add(pid, "person", name, VIEW, **fields)
        for rel in ("approve", "tasks", "review", "handoffs", "insights", "ideas", "changed", "areas", "owns"):
            ids = [i for i in R[rel] if i in held or i.startswith(("fy:", "pr:"))][:MAX[rel]]
            if ids:
                v.rel(pid, rel, ids, reverse=False)
                got = v.records[pid]["r"][rel]
                if rel in NOTED and any(W.get(i) for i in got):
                    v.records[pid].setdefault("rn", {})[rel] = [W.get(i, "") for i in got]
    # the people first, then what changed (which every person's card also points into)
    kids = root.get("c", [])
    root["c"] = [k for k in kids if k.startswith("fy:person/")] + [k for k in kids if not k.startswith("fy:person/")]
    for id in v.records:
        if not id.startswith("bucket:") and id != VIEW:
            xref.setdefault(id, []).append(VIEW)
    xref.setdefault(VIEW, []).append(VIEW)
    views.append(v)
    views.sort(key=lambda vw: (vw.order, vw.id))
    return v
