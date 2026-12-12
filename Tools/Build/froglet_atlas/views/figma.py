"""Figma view: every Figma design file and FigJam board the studio's crawl could open, with how each one evolved.

Reads only the committed snapshot Docs/LoopAtlas/views-in/figma/files.json, written by
Tools/Build/froglet_atlas/fetch_figma.py (a connector crawl now; the Figma REST API once a token is set). Groups:
design files, FigJam boards, and files known only by name (seen in an invite or access e-mail, never opened). Each
file holds its pages and a History container, one month per group, whose nodes are the dated events: comments,
saved versions, Figma notification e-mails and the Notion pages that link the file. A file relates to the loops,
vessels and modes it is about with `same` (found by name in its title, pages and comments), to the Notion pages that
link it with `docs`, to its people with `by`, to the months it was active with `when`, and a copy to its original
with `same`. Lenses: the last Figma activity about each atlas thing, Figma files about it, comments per file, and
Figma activity per month (the time view can read it).
"""
import collections
import datetime as _dt
import json

import froglet_atlas as fa

KIND_COLORS = {"design": "#a259ff", "figjam": "#ffc700", "page": "#9aa7b8", "event": "#58b4f0", "named": "#6b7685"}
EVENT_LABEL = {"comment": "Comment", "version": "Version", "email": "Notification", "notion": "Linked from Notion"}


PLURAL = {"comment": "comments", "version": "versions", "email": "notifications", "notion": "Notion links"}


def _month_name(m: str, evs: list) -> str:
    """'July 2025: 20 comments, 11 versions' - what a month held, not '2025-07 (31)'."""
    try:
        head = _dt.date.fromisoformat(m + "-01").strftime("%B %Y")
    except ValueError:
        head = m
    n = collections.Counter(e["kind"] for e in evs)
    parts = [f"{c} {PLURAL.get(k, k) if c > 1 else EVENT_LABEL.get(k, k).lower()}" for k, c in n.most_common(2)]
    return f"{head}: {', '.join(parts)}"


DAY_SPLIT = 40


def _day_name(d: str, evs: list) -> str:
    """'Tue 14 Jul 2025: 34 versions, 10 comments'."""
    try:
        head = _dt.date.fromisoformat(d).strftime("%a %d %b %Y").replace(" 0", " ")
    except ValueError:
        head = d
    n = collections.Counter(e["kind"] for e in evs)
    parts = [f"{c} {PLURAL.get(k, k) if c > 1 else EVENT_LABEL.get(k, k).lower()}" for k, c in n.most_common(2)]
    return f"{head}: {', '.join(parts)}"


def _month_about(evs: list) -> str:
    who = collections.Counter(e.get("who") for e in evs if e.get("who") and e.get("who") != "others")
    head = "One dated event" if len(evs) == 1 else f"{len(evs)} dated events"
    if not who:
        return head + "."
    names = [w for w, _ in who.most_common(3)]
    return f"{head}, {'by' if len(evs) == 1 or len(who) == 1 else 'mostly by'} {' and '.join(names) if len(names) < 3 else ', '.join(names[:2]) + ' and ' + names[2]}."


def _date(t: str):
    try:
        return _dt.date.fromisoformat((t or "")[:10])
    except ValueError:
        return None


def build(ctx):
    path = ctx.snapshot("figma") / "files.json"
    snap = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    files, named = snap.get("files", []), snap.get("named_only", [])
    notion_path = ctx.snapshot("notion") / "pages.json"
    notion_ids = {p["id"] for p in json.loads(notion_path.read_text(encoding="utf-8"))["pages"]} \
        if notion_path.exists() else set()
    v = fa.View("figma", "Figma", "figma", order=82, root_name="Froglet Figma and FigJam", root_kind="workspace",
                blurb="Every Figma design file and FigJam board the crawl could open: pages, comments, versions and "
                      "the months each was worked on, linked to the loops, vessels and Notion pages it is about.",
                kinds={"workspace": {"label": "Workspace"}, "section": {"label": "Group"},
                       "design": {"label": "Design file", "color": KIND_COLORS["design"]},
                       "figjam": {"label": "FigJam board", "color": KIND_COLORS["figjam"]},
                       "page": {"label": "Page", "color": KIND_COLORS["page"]},
                       "history": {"label": "History"}, "month": {"label": "Month"}, "day": {"label": "Day"},
                       "event": {"label": "Event", "color": KIND_COLORS["event"]},
                       "named": {"label": "Known by name", "color": KIND_COLORS["named"]}},
                status={"fresh": "#5bd38a", "aging": "#f7c948", "stale": "#e8452c", "denied": "#6b7685"},
                rels={"same": "About", "docs": "Linked from", "by": "People", "when": "Active in"},
                lens="figma-last", src=["Docs/LoopAtlas/views-in/figma/"], color="#a259ff")
    groups = {
        "design": v.bucket("figma", "design", "Design files", k="section",
                           d="Figma design files: screens, flows, style guides and pitch decks, with their pages."),
        "figjam": v.bucket("figma", "figjam", "FigJam boards", k="section",
                           d="FigJam boards: mind maps, game flows and workshops. Figma's connector does not read a "
                             "board's pages, so a board shows its comments and history only."),
    }
    today = _dt.date.today()
    last, about, comments_n, activity = {}, collections.defaultdict(set), {}, collections.Counter()
    for f in sorted(files, key=lambda f: f.get("first") or ""):
        rid = f"figma:{f['key']}"
        kind = "figjam" if f.get("type") == "figjam" else "design"
        lst = _date(f.get("last"))
        age = (today - lst).days if lst else None
        c = f.get("comments") or {}
        facts = [["Team", f.get("team") or "unknown"], ["Active", f"{(f.get('first') or '?')[:10]} to "
                                                                 f"{(f.get('last') or '?')[:10]}"]]
        if c.get("n"):
            facts.append(["Comments", f"{c['n']}{' (newest only)' if c.get('partial') else ''}, "
                                      f"{c.get('resolved', 0)} resolved"])
            facts.append(["By person", ", ".join(f"{k} {n}" for k, n in c.get("by_person", {}).items())])
        if f.get("versions"):
            facts.append(["Saved versions", f["versions"]])
        if f.get("by_month"):
            facts.append(["Per month", ", ".join(f"{m} {n}" for m, n in f["by_month"].items())])
        if f.get("copy_of"):
            facts.append(["Copy of", f"figma:{f['copy_of']}"])
        if f.get("access"):
            facts.append(["Access", "the crawl's account could not open it; ask its owner to share it"])
        links, auto = f.get("links") or [], list((f.get("auto") or {}).keys())
        if links:
            facts.append(["About (linked by hand)", ", ".join(links)])
        if auto:
            facts.append(["About (found by name)", ", ".join(auto)])
        people = sorted(f"P:{p}" for p in c.get("by_person", {}) if p != "others")
        st = "denied" if f.get("access") else None if age is None else \
            "fresh" if age <= 90 else "aging" if age <= 365 else "stale"
        v.add(rid, kind, f["name"], groups[kind], url=f.get("url"), f=facts, st=st, who=people or None,
              t=[f["first"][:10], f["last"][:10]] if f.get("first") else None,
              d=f"A {'FigJam board' if kind == 'figjam' else 'Figma design file'} with "
                f"{len(f.get('pages') or [])} pages and {len(f.get('history') or [])} dated events.",
              m={"comments": c.get("n", 0), "events": len(f.get("history") or []),
                 **({"age_days": age} if age is not None else {})},
              tg=["figma", kind], src="snapshot:views-in/figma/files.json")
        for pid, pname in f.get("pages") or []:
            v.add(f"{rid}/{pid}", "page", pname, rid, url=f"{f.get('url')}?node-id={pid.replace(':', '-')}",
                  m={"comments": sum(1 for e in f.get("history") or [] if e.get("page") == pid)})
        # history: one group per month, newest first, events inside
        hist = f.get("history") or []
        if hist:
            hid = f"{rid}#history"
            v.add(hid, "history", f"History ({len(hist)})", rid,
                  d="Every dated event the snapshot holds for this file, one group per month.")
            months = collections.defaultdict(list)
            for e in hist:
                months[e["t"][:7]].append(e)
            for m in sorted(months, reverse=True):
                mid = f"{hid}/{m}"
                v.add(mid, "month", _month_name(m, months[m]), hid, t=[f"{m}-01", f"{m}-28"],
                      d=_month_about(months[m]))
                v.rel(mid, "when", f"month:{m}", reverse=False)
                # a busy month (a design sprint can save hundreds of versions) splits into its days, so no month is
                # a wall of identical dots; event ids stay <month>/<n> either way
                days = collections.defaultdict(list)
                for e in months[m]:
                    days[e["t"][:10]].append(e)
                busy = len(months[m]) > DAY_SPLIT and len(days) > 1
                for d in sorted(days, reverse=True) if busy else ():
                    v.add(f"{mid}/{d}", "day", _day_name(d, days[d]), mid, t=[d, d], d=_month_about(days[d]))
                for i, e in enumerate(months[m]):
                    parent = f"{mid}/{e['t'][:10]}" if busy else mid
                    label = EVENT_LABEL.get(e["kind"], e["kind"])
                    text = e.get("text") or e.get("title") or e.get("label") or e.get("what") or ""
                    eid = f"{mid}/{i}"
                    v.add(eid, "event", f"{label}: {text[:60]}" if text else label, parent, d=text or None,
                          f=[["When", e["t"]], ["Who", e.get("who") or "-"]] +
                            ([["Resolved", "yes"]] if e.get("resolved") else []),
                          t=[e["t"][:10], e["t"][:10]], tg=[e["kind"]])
                    if e.get("who") and e["who"] != "others":
                        v.rel(eid, "by", f"P:{e['who']}", reverse=False)
                    if e.get("page") and f"{rid}/{e['page']}" in v.records:
                        v.rel(eid, "in", f"{rid}/{e['page']}")
                    if e["kind"] == "notion" and e["notion"] in notion_ids:
                        v.rel(rid, "docs", f"notion:{e['notion']}", reverse=False)
                    if e["kind"] in ("comment", "version", "email"):
                        activity[f"month:{m}"] += 1
                v.rel(rid, "when", f"month:{m}", reverse=False)
        if people:
            v.rel(rid, "by", people, reverse=False)
        for target in links + auto:
            v.rel(rid, "same", target, reverse=False)
            about[target].add(rid)
            if f.get("last") and f["last"][:10] > last.get(target, ""):
                last[target] = f["last"][:10]
        if f.get("last"):
            last[rid] = f["last"][:10]
        comments_n[rid] = c.get("n", 0)
    for f in files:
        if f.get("copy_of") and f"figma:{f['copy_of']}" in v.records:
            v.rel(f"figma:{f['key']}", "same", f"figma:{f['copy_of']}")
    if named:
        nb = v.bucket("figma", "named", "Known by name only", k="section",
                      d="Files seen only in an invite or access e-mail. The crawl had no link to open them; a "
                        "Figma token lists every file of the team and fills these in.")
        for n in named:
            v.add(f"{nb}/{fa.slug(n['name'] + '-' + n['seen'])}", "named", n["name"], nb,
                  f=[["Seen", n["seen"]], ["How", n["kind"]], ["Who", n.get("who") or "-"]],
                  t=[n["seen"], n["seen"]])
    v.records["figma"]["f"] = [["Files", len(files)], ["Known by name only", len(named)],
                               ["Snapshot", (snap.get("fetched") or "none")[:10]], ["How", snap.get("how") or "-"]]
    v.lens_add("figma-last", "Last Figma activity about it", last, kind="date", rollup="max",
               src="views-in/figma/files.json")
    v.lens_add("figma-files", "Figma files about it", {k: len(x) for k, x in about.items()}, unit="files",
               src="views-in/figma/files.json (names in titles, pages and comments)")
    v.lens_add("figma-comments", "Figma comments", comments_n, unit="comments", src="views-in/figma/files.json")
    if activity:
        v.lens_add("figma-activity-month", "Figma activity per month", dict(sorted(activity.items())),
                   unit="events", src="views-in/figma/files.json (comments, versions, notifications)")
    return v
