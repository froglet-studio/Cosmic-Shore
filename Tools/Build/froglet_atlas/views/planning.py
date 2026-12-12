"""Planning view: the studio's flow charts (Docs/LoopAtlas/flows/, which replace FigJam) and what they mean.

planning > Flow charts > each chart (flow:<slug>) > its roadmap stages and its sections > shapes
(flow:<slug>/<node id>) ; planning > Concepts > by where the game stands (in the game, partly, done differently,
not built, decided against) > each concept (concept:<id>, from flows/concepts.yaml).

A shape is `in` the concepts that read it, an arrow on a chart is `feeds` between two shapes, and a concept is
`about` the loops, vessels, elements and drivers it names, so a loop's card lists the 2025 boards that planned it.
Each chart is edited on its page, flows.html#<slug> (the Edit button on its card). Lenses: where the game stands on
each shape (1 built, 0.5 partly or done differently, 0 not built or dropped) and how many shapes carry each concept.
"""
import froglet_atlas as fa
from froglet_atlas import flows as fl

STAND_NAME = {"built": "In the game", "part": "Partly built", "changed": "Done differently now",
              "absent": "Not built yet", "dropped": "Decided against"}
STAND_COLOR = {"built": "#66d575", "part": "#ffcd29", "changed": "#3dadff", "absent": "#b3b3b3", "dropped": "#ff7a66"}


def _short(t: str, n: int = 80) -> str:
    t = " ".join(str(t or "").split())
    return t if len(t) <= n else t[:n - 1] + "…"


def build(ctx):
    root = ctx.repo / "Docs" / "LoopAtlas" / "flows"
    charts, con = fl.load_all(root), fl.load_concepts(root)
    v = fa.View("planning", "Planning", "planning", order=14, root_name="Planning",
                blurb="The studio's flow charts, recreated from FigJam and edited here, read against the game: every "
                      "shape linked to the loops it plans and marked with where the game stands on it today.",
                kinds={"flowchart": {"label": "Flow chart", "color": "#ffc700"},
                       "stage": {"label": "Roadmap stage", "color": "#f7c948"},
                       "section": {"label": "Section"}, "shape": {"label": "Shape", "color": "#c2e5ff"},
                       "concept": {"label": "Concept", "color": "#e478c0"}, "group": {"label": "Group"}},
                status={s: {"label": STAND_NAME[s], "color": STAND_COLOR[s]} for s in STAND_NAME},
                rels={"in": "Concepts", "holds": "Shapes", "feeds": "Leads to", "fedBy": "Comes from",
                      "about": "About", "same": "Same"},
                lens="flow-standing", src=["Docs/LoopAtlas/flows/"], color="#ffc700")
    by = {c["id"]: c for c in con.get("concepts") or []}
    charts_b = v.bucket("planning", "charts", "Flow charts",
                        d="Every flow chart: the FigJam boards, recreated in full, and the charts drawn on the atlas. "
                          "Open one to read, search and edit it.")
    std_val: dict[str, float] = {}
    for slug, f in charts.items():
        cid, o, st = f"flow:{slug}", f.get("origin") or {}, f.get("status") or {}
        facts = [["Shapes", len(f["nodes"])], ["Arrows", len(f["edges"])], ["Sections", len(f["sections"])]]
        if o.get("authored"):
            facts.append(["Authored", " to ".join(o["authored"])])
        if o.get("key"):
            facts.append(["FigJam original (retired)", f"figma:{o['key']}"])
        for k, label in (("age", "Age"), ("standing", "Standing"), ("use", "How to use it")):
            if st.get(k):
                facts.append([label, st[k]])
        t = o.get("authored") or ([o["made"], o["made"]] if o.get("made") else None)
        v.add(cid, "flowchart", f["name"], charts_b, d=st.get("standing") or f"A flow chart on the atlas ({slug}).",
              f=facts, t=t, url=f"flows.html#{slug}", path=f"Docs/LoopAtlas/flows/{slug}.yaml",
              tg=["flow chart", "figjam" if o.get("tool") == "figjam" else "atlas"], src=f"Docs/LoopAtlas/flows/{slug}.yaml",
              m={"shapes": len(f["nodes"])})
        if o.get("key"):
            v.rel(cid, "same", f"figma:{o['key']}", reverse=False)
        # roadmap stages, with where the game stands on each
        standing = fl.standing(f, con)
        for s in sorted(f.get("stages") or [], key=lambda s: s.get("order", 0)):
            row = standing.get(s["id"], {})
            sid = f"{cid}/stage/{s['id']}"
            n = row.get("n", {})
            v.add(sid, "stage", s["name"], cid, d=s.get("note"),
                  f=[["Where the game is", f"{round(row['score'] * 100)}%" if row.get("score") is not None else "–"],
                     ["Shapes with a concept", f"{row.get('meant', 0)} of {row.get('shapes', 0)}"]]
                  + [[STAND_NAME[k], n[k]] for k in STAND_NAME if n.get(k)],
                  m={"standing": round(row["score"], 2)} if row.get("score") is not None else None,
                  tg=["roadmap", s.get("when", "")])
            for c_id in sorted(row.get("concepts", {}), key=lambda k: -row["concepts"][k])[:12]:
                v.rel(sid, "about", f"concept:{c_id}", reverse=False)
        # sections, then shapes
        secs = {s["id"]: s for s in f["sections"]}
        for s in sorted(f["sections"], key=lambda s: (s.get("in") is not None, s["y"], s["x"])):
            if s.get("group"):
                continue
            v.add(f"{cid}/{s['id']}", "section", s.get("name") or "Section", cid, url=f"flows.html#{slug}/{s['id']}")
        for s in f["sections"]:  # nested sections under their parent, once every section exists
            par = s.get("in")
            while par and secs.get(par, {}).get("group"):
                par = secs[par].get("in")
            if not s.get("group") and par and v.has(f"{cid}/{par}"):
                v.place(f"{cid}/{s['id']}", f"{cid}/{par}")
        loose = None
        for n in f["nodes"]:
            if not str(n.get("t", "")).strip() or n.get("hidden"):
                continue
            par = n.get("in")
            while par and secs.get(par, {}).get("group"):
                par = secs[par].get("in")
            if par and v.has(f"{cid}/{par}"):
                parent = f"{cid}/{par}"
            else:
                loose = loose or v.add(f"{cid}/loose", "group", "Outside any section", cid) and f"{cid}/loose"
                parent = loose
            nid = f"{cid}/{n['id']}"
            cs = fl.concepts_of(con, slug, n)
            best = min((by[c]["now"] for c in cs), key=lambda s: list(STAND_NAME).index(s)) if cs else None
            v.add(nid, "shape", _short(n["t"]), parent, d=" ".join(n["t"].split()) if len(n["t"]) > 80 else None,
                  st=best, url=f"flows.html#{slug}/{n['id']}", tg=[t for t in (f"{n.get('fill')} shapes" if n.get("fill") else "",
                                                                  f"{n.get('s', '').lower().replace('_', ' ')}s" if n.get("s") else "") if t])
            if cs:
                std_val[nid] = fl.WEIGHT[best]
        for e in f["edges"]:
            a, b = f"{cid}/{e['a']}", f"{cid}/{e['b']}"
            if v.has(a) and v.has(b) and a != b:
                v.rel(a, "feeds", b)
    # concepts, grouped by where the game stands
    con_b = v.bucket("planning", "concepts", "Concepts",
                     d="What the charts mean, joined to the atlas: each concept names one idea, the shapes that carry "
                       "it, the loops and drivers it is about, and where the game stands on it today "
                       f"(checked {con.get('checked', '')}). Source: Docs/LoopAtlas/flows/concepts.yaml.")
    count: dict[str, int] = {}
    for st_id, label in STAND_NAME.items():
        members = [c for c in con.get("concepts") or [] if c["now"] == st_id]
        if not members:
            continue
        g = v.bucket(con_b, f"concepts/{st_id}", label)
        for c in members:
            kid = f"concept:{c['id']}"
            facts = [["The game today", c["game"]]] if c.get("game") else []
            if c.get("insight"):
                facts.append(["What joining them shows", c["insight"]])
            if c.get("answers"):
                facts.append(["May answer", c["answers"]])
            v.add(kid, "concept", c["name"], g, d=c["is"], f=facts, st=st_id, src="Docs/LoopAtlas/flows/concepts.yaml",
                  tg=["concept", st_id] + list(c.get("drivers") or []))
            v.rel(kid, "about", list(c.get("about") or []) + [f"term:drivers/{d}" for d in c.get("drivers") or []]
                  + ([c["answers"]] if c.get("answers") and c["answers"] not in (c.get("about") or []) else []))
    for slug, f in charts.items():
        for n in f["nodes"]:
            nid = f"flow:{slug}/{n['id']}"
            if not v.has(nid):
                continue
            cs = fl.concepts_of(con, slug, n)
            for c in cs:
                count[c] = count.get(c, 0) + 1
            if cs:
                v.rel(nid, "in", [f"concept:{c}" for c in cs])
    for c, k in count.items():
        v.get(f"concept:{c}").setdefault("m", {})["shapes"] = k
    v.records["planning"]["f"] = [["Flow charts", len(charts)], ["Concepts", len(con.get("concepts") or [])],
                                  ["Shapes", sum(len(f["nodes"]) for f in charts.values())]]
    v.records["planning"]["url"] = "flows.html"
    v.lens_add("flow-standing", "Where the game stands on it", std_val, unit="of 1", rollup="mean",
               src="Docs/LoopAtlas/flows/concepts.yaml (1 built, 0.5 partly or done differently, 0 not built or dropped)")
    v.lens_add("flow-concept-shapes", "Shapes that carry the concept", {f"concept:{k}": n for k, n in count.items()},
               unit="shapes", src="Docs/LoopAtlas/flows/concepts.yaml")
    return v
