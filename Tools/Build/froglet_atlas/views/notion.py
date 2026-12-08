"""Notion view: Froglet Games' Notion workspace as a tree, linked to the loops, vessels and modes each page is about.

Reads only the committed snapshot Docs/LoopAtlas/views-in/notion/ (pages.json, databases.json), written by
Tools/Build/froglet_atlas/fetch_notion.py. The tree follows each page's breadcrumb: a page whose own breadcrumb is
another page's is placed under that page; otherwise it hangs under a bucket per breadcrumb step. A page about a loop,
vessel or game mode relates to it with `same` (hand links from the crawl and links found by name alike; the card says
which). Lenses: how many Notion pages are about each atlas thing, the latest Notion edit about it, the age of every
page, and the task trackers' rows per person and per month (the contributor and time views can read them).
"""
import collections
import datetime as _dt
import json

import froglet_atlas as fa

TOPIC_KIND = {"lore": "lore", "pilot": "lore", "tabletop": "lore", "task": "task", "tasks": "task", "bug": "task",
              "meeting": "meeting", "standup": "meeting", "design-doc": "design", "design": "design",
              "vessel": "design", "game-mode": "design", "marketing": "business", "business": "business",
              "engineering": "engineering", "analytics": "engineering", "pm": "pm", "roadmap": "pm",
              "milestone": "pm", "dashboard": "pm"}
# Jog Builds categories -> the loops they serve (others have no loop: website, pitch, admin, ...)
CATEGORY_LOOPS = {"gameplay": ["L:arcade"], "multiplayer": ["L:arc.social"], "Activation": ["L:arc.activation"],
                  "Lore": ["L:era.world"], "App Shell": ["L:sitting"], "core": ["L:era"]}
KIND_COLORS = {"design": "#4fc1c6", "lore": "#a978f2", "task": "#f7c948", "meeting": "#58b4f0", "business": "#f39a4f",
               "engineering": "#6c8cff", "pm": "#e478c0", "page": "#9aa7b8", "database": "#5bd38a"}


def kind_of(p):
    if p.get("type") == "database":
        return "database"
    for t in p.get("topics", []):
        if t in TOPIC_KIND:
            return TOPIC_KIND[t]
    return "page"


def build(ctx):
    snap = ctx.snapshot("notion")
    pj, dj = snap / "pages.json", snap / "databases.json"
    pages = json.loads(pj.read_text(encoding="utf-8"))["pages"] if pj.exists() else []
    dbs = json.loads(dj.read_text(encoding="utf-8"))["databases"] if dj.exists() else []
    fetched = json.loads(pj.read_text(encoding="utf-8")).get("fetched", "") if pj.exists() else ""
    v = fa.View("notion", "Notion", "notion", order=80, root_name="Froglet Games Notion", root_kind="workspace",
                blurb="The Notion workspace: design docs, lore, task trackers, meetings and business pages, each "
                      "linked to the loops, vessels and modes it is about.",
                kinds={"workspace": {"label": "Workspace"}, "section": {"label": "Section"},
                       **{k: {"label": k.capitalize(), "color": c} for k, c in KIND_COLORS.items()}},
                status={"fresh": "#5bd38a", "aging": "#f7c948", "stale": "#e8452c"},
                rels={"same": "About", "in": "Database"}, lens="notion-age",
                src=["Docs/LoopAtlas/views-in/notion/"], color="#9aa7b8")
    today = _dt.date.today()
    by_trail = {}
    for p in pages:
        trail = " / ".join(x for x in (p.get("path"), p["title"]) if x)
        by_trail.setdefault(trail, f"notion:{p['id']}")

    def section(path: str) -> str:
        parent = "notion"
        acc = []
        for step in [s.strip() for s in path.split(" / ") if s.strip()]:
            acc.append(step)
            trail = " / ".join(acc)
            if trail in by_trail and by_trail[trail] in v.records:
                parent = by_trail[trail]
                continue
            parent = v.bucket(parent, fa.slug(trail)[:120], step, k="section")
        return parent

    ages, about, latest = {}, collections.defaultdict(list), {}
    db_by_source = {d.get("data_source"): f"notion:{d['id']}" for d in dbs if d.get("data_source")}
    # pages shallowest first, so a parent page exists before its children look for it
    for p in sorted(pages, key=lambda p: (p.get("path", "").count(" / ") if p.get("path") else -1, p["title"])):
        rid = f"notion:{p['id']}"
        edited = p.get("edited") or None
        age = None
        if edited:
            try:
                age = (today - _dt.date.fromisoformat(edited[:10])).days
            except ValueError:
                pass
        links, auto = p.get("links", []), p.get("auto", [])
        facts = [["Where", p.get("path") or "top level"], ["Last edited", edited or "unknown"]]
        if links:
            facts.append(["About (linked by hand)", ", ".join(links)])
        if auto:
            facts.append(["About (found by name)", ", ".join(auto)])
        v.add(rid, kind_of(p), p["title"], None, d=p.get("summary"), url=p.get("url"), f=facts,
              t=[edited, edited] if edited else None, tg=p.get("topics"),
              st=None if age is None else ("fresh" if age <= 90 else "aging" if age <= 365 else "stale"),
              m={"age_days": age} if age is not None else None, src="snapshot:views-in/notion/pages.json")
        v.place(rid, section(p.get("path", "")))
        if age is not None:
            ages[rid] = age
        for target in links + auto:
            v.rel(rid, "same", target, reverse=False)
            about[target].append(rid)
            if edited and edited > latest.get(target, ""):
                latest[target] = edited
        if p.get("db") and p["db"] in db_by_source:
            v.rel(rid, "in", db_by_source[p["db"]], reverse=False)
    # databases: the task trackers carry who and when
    trackers = v.bucket("notion", "trackers", "Task trackers and databases", k="section",
                        d="Every Notion database the crawl found, with its rows counted by status, person and month.")
    tasks_by_person, tasks_by_month = collections.Counter(), collections.Counter()
    area_rows, area_by = {}, {}
    for d in dbs:
        rid = f"notion:{d['id']}"
        facts = [["Rows", d.get("rows")]]
        if d.get("date_range"):
            facts.append(["Spans", " to ".join(d["date_range"])])
        for label, key in (("By status", "by_status"), ("By person", "by_person")):
            if d.get(key):
                facts.append([label, ", ".join(f"{k} {n}" for k, n in d[key].items())])
        if d.get("properties"):
            facts.append(["Fields", ", ".join(d["properties"])])
        people = [f"P:{k}" for k in (d.get("by_person") or {}) if k not in ("others", "(unassigned)")]
        rec = v.add(rid, "database", d["title"], None, d=d.get("notes"), url=d.get("url"), f=facts,
                    t=list(d["date_range"]) if d.get("date_range") else None, who=people or None,
                    m={"rows": d.get("rows") or 0, **{f"status_{fa.slug(k)}": n for k, n in (d.get("by_status") or {}).items()}},
                    src="snapshot:views-in/notion/databases.json")
        if rec.get("p") is None:
            v.place(rid, trackers)
        if people:
            v.rel(rid, "by", people, reverse=False)
        # a tracker's categories: rows opened and closed per month, who carried them, the loop they serve
        per_person = d.get("by_person_category") or {}
        for cat, months in (d.get("by_category_month") or {}).items():
            cid = f"{rid}#cat-{fa.slug(cat)}"
            n = sum(x[1] for x in months.values())
            done = sum(x[0] for x in months.values())
            who = {p: c[cat] for p, c in per_person.items() if c.get(cat)}
            v.add(cid, "task", f"{cat} ({n})", rid, d=f"Rows in category {cat}: {n} opened, {done} done or closed.",
                  f=[["Per month (done/opened)", ", ".join(f"{m} {x[0]}/{x[1]}" for m, x in sorted(months.items()))]] +
                    ([["Assigned", ", ".join(f"{p} {c}" for p, c in sorted(who.items(), key=lambda x: -x[1]))]] if who else []),
                  m={"rows": n, "done": done}, t=[min(months) + "-01", max(months) + "-28"],
                  who=[f"P:{p}" for p in who if p != "others"] or None, tg=["tracker-category", cat])
            if CATEGORY_LOOPS.get(cat):
                v.rel(cid, "same", CATEGORY_LOOPS[cat], reverse=False)
            area_rows[cid] = n
            if who:
                area_by[cid] = {f"P:{p}": c for p, c in who.items() if p != "others"}
        is_tasks = any(t in ("person", "people") for t in (d.get("properties") or {}).values()) or "Jog" in d["title"]
        if is_tasks:
            for who, n in (d.get("by_person") or {}).items():
                if who not in ("others", "(unassigned)"):
                    tasks_by_person[f"P:{who}"] += n
            for month, n in (d.get("by_month") or {}).items():
                tasks_by_month[f"month:{month}"] += n
    v.records["notion"]["f"] = [["Pages", len(pages)], ["Databases", len(dbs)], ["Snapshot", fetched[:10] or "none"]]
    v.lens_add("notion-age", "Notion page age", ages, unit="days", rollup="min", src="views-in/notion/pages.json")
    v.lens_add("notion-pages", "Notion pages about it", {k: len(x) for k, x in about.items()}, unit="pages",
               src="views-in/notion/pages.json (links and names)")
    v.lens_add("notion-latest", "Latest Notion edit about it", latest, kind="date", rollup="max",
               src="views-in/notion/pages.json")
    if tasks_by_person:
        v.lens_add("notion-tasks-person", "Notion tracker rows per person", dict(tasks_by_person), unit="rows",
                   src="views-in/notion/databases.json (Jog Builds, Sprint Builds)")
    if area_rows:
        v.lens_add("notion-tracker-area", "Tracker rows per category", area_rows, unit="rows", by=area_by or None,
                   src="views-in/notion/databases.json (Jog Builds 2026 by Category)")
    if tasks_by_month:
        v.lens_add("notion-tasks-month", "Notion tracker rows opened per month", dict(sorted(tasks_by_month.items())),
                   unit="rows", src="views-in/notion/databases.json")
    return v
