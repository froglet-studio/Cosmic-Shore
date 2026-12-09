"""Studio view: the studio today. What is in flight, and how the atlas itself is doing.

studio > In flight (every open pull request, under the person who opened it; halo = its CI; `code` = the files it
         changes, so every card whose code a PR touches shows it moving on the map and lists it under "In flight")
       > The atlas's own measures (PRs that name an atlas id, map moves per week, Proposed to Current time, the holes
         left: Current loops nothing measures and C# files no test suite covers, who changes the atlas)
       > Live telemetry (waits on the analytics key; the Instrumentation view holds the events and lenses)

Source: Docs/LoopAtlas/views-in/studio/studio.json (`python3 Tools/Build/fetch_studio.py`), the map's ledger
(Docs/LoopAtlas/ledger.jsonl), the loop model, and the test suites (Tools/Build/froglet_atlas/views/tests.py).
"""
import json
import re
import statistics
from collections import Counter
from datetime import date

import froglet_atlas as fa

CI = {"pass": "pass", "fail": "fail", "running": "running", "none": "none"}


def person_of(login: str, team: list) -> str | None:
    """A GitHub login -> the person in Docs/TEAM.json whose names or email local parts match it."""
    lo = (login or "").lower()
    for p in team:
        keys = [n.lower() for n in p.get("names", [])] + [p.get("name", "").lower()]
        keys += [e.split("@")[0].split("+")[-1].lower() for e in p.get("emails", [])]
        if lo in keys or any(k and k.replace(" ", "") == lo for k in keys):
            return p["name"]
    return None


def week(iso: str) -> str:
    y, w, _ = date.fromisoformat(iso[:10]).isocalendar()
    return f"{y}-W{w:02d}"


def build(ctx):
    v = fa.View("studio", "Studio", "studio", order=12, root_name="The studio today",
                blurb="What is in flight right now (every open PR, its CI, the code it changes: those cards carry "
                      "moving tokens on every view) and the atlas's own measures. Snapshot from fetch_studio.py.",
                kinds={"pr": {"label": "Open pull request", "color": "#ffa700", "shape": "circle"},
                       "person": {"label": "Person", "color": "#ff7ac0", "shape": "pill"},
                       "measure": {"label": "Atlas measure", "color": "#0ec0b6", "shape": "diamond"},
                       "task": {"label": "Planned task", "color": "#b48cff", "shape": "pill"},
                       "group": {"label": "Group"}},
                status={"pass": "#5bd38a", "fail": "#e8452c", "running": "#f7c948", "none": "#9aa7b8",
                        "good": "#5bd38a", "watch": "#f7c948", "low": "#e8452c", "planned": "#9aa7b8", "building": "#f7c948"},
                rels={"code": "Changes", "by": "By", "did": "Opened", "task": "Builds", "prs": "Pull requests building it", "checkedBy": "Suites that test its code"},
                src=["Docs/LoopAtlas/views-in/studio/studio.json", "Docs/LoopAtlas/ledger.jsonl",
                     "Docs/LoopAtlas/model.json"], color="#ffa700")
    snap = ctx.json("Docs/LoopAtlas/views-in/studio/studio.json", {}) or {}
    team = (ctx.json("Docs/TEAM.json", {}) or {}).get("people", [])
    fetched = (snap.get("fetched") or "")[:16].replace("T", " ")

    # ------------------------------------------------------------------ in flight
    fl = v.bucket("studio", "inflight", "In flight", d=f"Every open pull request on {fetched} UTC, under the person "
                  "who opened it. A card whose code a PR changes shows it moving and lists it under In flight.")
    people = {}
    for p in sorted(snap.get("open", []), key=lambda x: x["updated"], reverse=True):
        who = person_of(p["by"], team) or p["by"]
        if who not in people:
            people[who] = v.bucket(fl, "by/" + fa.slug(who), who, k="person",
                                   x=[f"P:{who}"] if person_of(p["by"], team) else None)
        pid = f"pr:{p['n']}"
        files = [f for f in p.get("files", []) if not f.endswith(".meta")]
        dirs = Counter("/".join(f.split("/")[:3]) for f in files)
        v.add(pid, "pr", f"#{p['n']} {p['title']}"[:120], people[who], st=CI.get(p.get("ci"), "none"), url=p.get("url"),
              t=[p["created"][:10], p["updated"][:10]], tg=[p["branch"], str(p["n"])],
              d=f"{p['branch']} · {len(files)} files · CI {p.get('ci', 'none')}" + (" · draft" if p.get("draft") else ""),
              f=[["Branch", p["branch"]], ["Opened by", who], ["Opened", p["created"][:10]], ["Updated", p["updated"][:16].replace("T", " ")],
                 ["CI on its head", p.get("ci", "none")], ["Files", str(len(files))],
                 ["Mostly in", ", ".join(d for d, _ in dirs.most_common(3))], ["Names an atlas id", "yes" if p.get("names_atlas") else "no"]],
              m={"files": len(files)})
        if files:
            v.rel(pid, "code", [fa.file_id(f) for f in files[:80]], reverse=False)
        if person_of(p["by"], team):
            v.rel(pid, "by", f"P:{who}", reverse=False)
    for b in people.values():
        v.records[b].setdefault("m", {})["prs"] = len(v.records[b].get("c", []))
    tasks_of_prs(ctx, v, snap.get("open", []))

    # ------------------------------------------------------------------ the atlas's own measures
    ms = v.bucket("studio", "measures", "The atlas's own measures", d="The tool held to the same standard as the game "
                  "(the Froglet Atlas Vision, How we'll know). Each one says where it comes from.")

    def measure(key, name, value, d, st, facts, m):
        v.add(f"metric:atlas/{key}", "measure", f"{name}: {value}", ms, d=d, st=st, f=facts, m=m)

    merged = snap.get("merged", [])
    if merged:
        n_at = sum(1 for p in merged if p.get("names_atlas"))
        by_wk = Counter(week(p["merged"]) for p in merged if p.get("names_atlas"))
        measure("prs-naming", "PRs that name an atlas id", f"{n_at} of the last {len(merged)}",
                "Work that starts from the map names what it changes. Counted in merged PR bodies (an atlas id such "
                "as V:Squirrel, or the atlas itself).", "good" if n_at * 4 >= len(merged) else "watch" if n_at else "low",
                [["Merged PRs read", str(len(merged))], ["Naming an atlas id", str(n_at)]]
                + [[f"Week {k}", str(c)] for k, c in sorted(by_wk.items())[-6:]], {"value": n_at})
    ledger = []
    for line in ctx.read("Docs/LoopAtlas/ledger.jsonl", "").splitlines():
        try:
            ledger.append(json.loads(line))
        except ValueError:
            pass
    if ledger:
        wk = Counter(week(e["at"]) for e in ledger if e.get("at"))
        verbs = Counter(e.get("verb") for e in ledger)
        measure("moves", "Map moves", f"{len(ledger)} ({len(wk)} weeks)", "Ideas, plans, enactments and drops applied "
                "from the map by the steward (Docs/LoopAtlas/ledger.jsonl).", "good" if len(ledger) >= 20 else "watch",
                [[f"Week {k}", str(c)] for k, c in sorted(wk.items())[-8:]] + [[f"{k}", str(c)] for k, c in verbs.most_common()],
                {"value": len(ledger)})
        start, done = {}, {}
        for e in ledger:
            t = e.get("target")
            if e.get("verb") in ("idea", "propose") and t not in start:
                start[t] = e["at"]
            if e.get("verb") in ("done", "now"):
                done[t] = e["at"]
        days = [(date.fromisoformat(done[t][:10]) - date.fromisoformat(start[t][:10])).days for t in done if t in start]
        measure("prop-to-current", "Proposed to Current", f"median {statistics.median(days):.0f} days" if days else "none yet",
                "How fast an idea on the map becomes game: from its first idea or proposal to done, per target.",
                "good" if days else "watch", [["Reached Current", str(len(days))], ["Still on the way", str(len(start) - len(days))]],
                {"value": len(days)})
    nodes = ctx.model.get("nodes", [])
    blind = [n["id"] for n in nodes if n.get("now") and not n.get("measure")]
    measure("blind-loops", "Current loops nothing measures", f"{len(blind)} of {sum(1 for n in nodes if n.get('now'))}",
            "A loop in the game with no measure (model.json) cannot show whether a change helped.",
            "good" if not blind else "watch" if len(blind) < 10 else "low", [["Loops", ", ".join(blind[:30])]],
            {"value": len(blind)})
    try:
        from froglet_atlas.views import tests as T  # noqa: PLC0415  (the same index the Tests view builds)
    except ImportError:
        T = None
    if T is None:
        import importlib.util
        spec = importlib.util.spec_from_file_location("fa_tests_view", fa.REPO / "Tools/Build/froglet_atlas/views/tests.py")
        T = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(T)
    types = T.type_index(ctx)
    covered = set()
    for p in ctx.files("Assets", "*Tests.cs"):
        if "/Editor/" not in ctx.rel(p):
            continue
        text = p.read_text(errors="replace")
        for name in set(T.IDENT.findall(text)):
            if name in types:
                covered.add(types[name])
    game = [ctx.rel(p) for p in ctx.files("Assets/_Scripts", "*.cs") if "/Tests/" not in ctx.rel(p) and "/Editor/" not in ctx.rel(p)]
    unc = [f for f in game if f not in covered]
    pct = 100 * (len(game) - len(unc)) / max(1, len(game))
    measure("untested", "Game C# files no suite names", f"{len(unc)} of {len(game)} ({pct:.0f}% named by a test)",
            "Files outside Editor/ whose types no edit-mode suite names. The Tests view's coverage lens shows where.",
            "good" if pct >= 60 else "watch" if pct >= 30 else "low", [["Covered files", str(len(game) - len(unc))]],
            {"value": len(unc)})
    commits = snap.get("atlas_commits", [])
    if commits:
        who = Counter(person_of(c.get("login") or "", team) or c.get("login") or c.get("author") for c in commits)
        measure("contributors", "People changing the atlas", f"{len(who)}",
                "Commits to the view generators and workbenches on bleeding-edge (the last 100 per path): a shared "
                "platform or one person's tool.", "good" if len(who) >= 3 else "watch",
                [[k or "?", str(c)] for k, c in who.most_common()], {"value": len(who)})

    # ------------------------------------------------------------------ telemetry
    v.add("studio/telemetry", "group", "Live telemetry", "studio", x=["data"],
          d="Waits on the analytics key: once Froglet Analytics can be read, the Instrumentation view's live lenses "
            "(events by mode, vessel and loop) colour every view, and these measures gain play numbers.")
    v.lens_add("inflight", "Open PRs changing it", {f: 1 for r in v.records.values() if r.get("k") == "pr"
                                                    for f in (r.get("r") or {}).get("code", [])},
               unit="PRs", src="Docs/LoopAtlas/views-in/studio/studio.json")
    return v


def planned_tasks(ctx) -> list[dict]:
    """Every planned or building thing on the map, with the atlas id of its card: loops and items with a plan or a
    build order, and proposals past Proposed. {id, key, name, branch, measure, stage}."""
    import yaml  # noqa: PLC0415
    model = ctx.model
    out = []
    for n in model.get("nodes", []):
        if n.get("build") or (n.get("plan") or {}).get("s") == "decided":
            out.append({"id": f"L:{n['id']}", "key": n["id"], "name": n.get("name", n["id"]),
                        "branch": (n.get("build") or {}).get("branch", ""), "measure": n.get("measure") or "",
                        "stage": "building" if n.get("build") else "planned"})
    items = (yaml.safe_load(ctx.read("Docs/LoopAtlas/model/items.yaml", "")) or {}).get("items", []) or []
    for i in items:
        if i.get("build") or (i.get("plan") or {}).get("s") == "decided":
            out.append({"id": f"I:{i['id']}", "key": i["id"], "name": i.get("name", i["id"]),
                        "branch": (i.get("build") or {}).get("branch", ""), "measure": i.get("measure") or "",
                        "stage": "building" if i.get("build") else "planned"})
    for p in model.get("proposals", []):
        if p.get("stage") in ("planned", "building"):
            out.append({"id": f"I:{p['id']}", "key": p["id"], "name": p.get("title", p["id"]),
                        "branch": p.get("branch", ""), "measure": p.get("measure") or "", "stage": p["stage"]})
    return out


def suite_files(ctx) -> dict:
    """{suite id: set of repo files it covers}, by the same rule as the Tests view (types a suite names)."""
    import importlib.util  # noqa: PLC0415
    spec = importlib.util.spec_from_file_location("fa_tests_view_s", fa.REPO / "Tools/Build/froglet_atlas/views/tests.py")
    T = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T)
    types = T.type_index(ctx)
    out = {}
    for p in ctx.files("Assets", "*Tests.cs"):
        rel = ctx.rel(p)
        if "/Editor/" not in rel:
            continue
        text = p.read_text(errors="replace")
        found = {types[p.stem[:-5]]} if p.stem[:-5] in types else set()
        found |= {types[n] for n in T.IDENT.findall(text) if n in types}
        out[f"test:{p.stem}"] = found
    return out


def tasks_of_prs(ctx, v, prs: list) -> None:
    """Station 9: zooming into a planned task shows its PR, the suites that test the PR's code and its measure. A PR
    builds a task when its branch is the task's build branch, or its title or branch names the task's id."""
    tasks = planned_tasks(ctx)
    suites = suite_files(ctx)
    tb = v.bucket("studio", "tasks", "Planned tasks", d="Everything planned or being built on the map, each with the "
                  "pull request building it, the suites that test that PR's code, and the measure that will show it helped.")
    tid = {}
    for t in tasks:
        tid[t["id"]] = f"task:{t['key']}"
        v.add(tid[t["id"]], "task", t["name"], tb, x=[t["id"]], st=t["stage"],
              d=f"{t['stage'].capitalize()}" + (f" on {t['branch']}" if t["branch"] else "") + ".",
              f=[["Stage", t["stage"]], ["Build branch", t["branch"] or "none yet"],
                 ["Measure", t["measure"] or "none yet: a task with no measure cannot show it helped"]])
    for p in prs:
        pid = f"pr:{p['n']}"
        hay = f"{p.get('title', '')} {p.get('branch', '')}"
        hit = [t for t in tasks if (t["branch"] and t["branch"] == p.get("branch"))
               or (len(t["key"]) >= 4 and re.search(r"(?<![\w.-])" + re.escape(t["key"]) + r"(?![\w-])", hay))]
        files = {f for f in p.get("files", []) if f.endswith(".cs")}
        checked = sorted(s for s, fs in suites.items() if fs & files)
        rec = v.records[pid]
        if hit:
            v.rel(pid, "task", [t["id"] for t in hit], reverse=False)
            for t in hit:
                v.rel(tid[t["id"]], "prs", pid)
                if checked:
                    v.rel(tid[t["id"]], "checkedBy", checked[:40], reverse=False)
            rec.setdefault("f", []).append(["Builds", ", ".join(f"{t['name']} ({t['stage']})" for t in hit)])
            ms = [t["measure"] for t in hit if t["measure"]]
            if ms:
                rec["f"].append(["Measure", "; ".join(ms)])
        if checked:
            v.rel(pid, "checkedBy", checked[:40], reverse=False)
            rec.setdefault("f", []).append(["Suites testing its code", str(len(checked))])
        elif files:
            rec.setdefault("f", []).append(["Suites testing its code", "none name its types"])
