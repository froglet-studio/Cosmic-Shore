"""Loops view: the Loop Atlas model (Docs/LoopAtlas/model.json) as a zoomable tree.

era > arcs, sittings > places > rounds > ... ; the fleet loop holds every vessel > its verbs and combos (with their
nested sub-loops and AI genes). Holes and build orders hang under the loop they belong to. Ids match the Code Atlas
(`L:<loop>`, `L:vessel/<V>`, `L:verb/<V>/<Element>`), so the code view's Code rings and this view are the same nodes.
"""
import froglet_atlas as fa

ELEMENTS = ["Time", "Charge", "Mass", "Space", "Omni"]
TIER_COLORS = ["#9aa7b8", "#4fc1c6", "#58b4f0", "#6c8cff", "#a978f2", "#e478c0", "#f39a4f", "#f7c948"]


def fmt_span(t):
    if not t:
        return ""

    def one(s):
        s = float(s)
        for unit, n in (("d", 86400), ("h", 3600), ("min", 60)):
            if s >= n:
                return f"{s / n:.0f} {unit}"
        return f"{s:g} s"
    return f"{one(t[0])} – {one(t[1])}"


def layer_of(node):
    i = node.get("in")
    return {"x": "x", "px": "plan"}.get(i)


def build(ctx):
    M = ctx.model
    tiers = {t["id"]: t for t in M["tiers"]}
    drivers = {d["id"]: d for d in M["drivers"]} if isinstance(M["drivers"][0], dict) else {}
    v = fa.View("loops", "Loops", "L:era", order=10, root_name="The long game", root_kind="loop",
                blurb="The Loop Atlas: every gameplay loop from one input to months of play, on three layers.",
                kinds={"loop": {"label": "Loop"}, "place": {"label": "Place"}, "hub": {"label": "Sitting"},
                       "fleet": {"label": "Fleet"}, "vessel": {"label": "Vessel"}, "verb": {"label": "Verb"},
                       "combo": {"label": "Combo"}, "hole": {"label": "Hole", "color": "#e8452c"},
                       "build": {"label": "Build order", "color": "#f7c948"}, "phase": {"label": "Phase"}},
                status={"signed": "#5bd38a", "built": "#4fc1c6", "part": "#f7c948", "dark": "#e8452c",
                        "queued": "#f7c948", "building": "#58b4f0"},
                rels={"code": "Code", "feeds": "Feeds", "fedBy": "Fed by", "measures": "Measured by",
                      "docs": "Source docs", "train": "Trains", "trainedBy": "Trained by", "cross": "Crosses to"},
                src=["Docs/LoopAtlas/model.json"], color="#4fc1c6")
    nodes = {n["id"]: n for n in M["nodes"]}
    order = [n["id"] for n in M["nodes"]]
    # records first, then placement in model order (parents before children is not guaranteed)
    for nid in order:
        n = nodes[nid]
        facts = [["Tier", f"{n['tier']} {tiers.get(n['tier'], {}).get('term', '')}"]]
        if n.get("t"):
            facts.append(["One pass", fmt_span(n["t"])])
        if n.get("reps"):
            facts.append(["Passes per parent", f"{n['reps']} {n.get('repsOf', '')}".strip()])
        if n.get("drivers"):
            facts.append(["Drivers", ", ".join(n["drivers"])])
        for lay, word in (("now", "Now"), ("plan", "Planned"), ("prop", "Proposed")):
            if n.get(lay):
                facts.append([word, f"{n[lay].get('s', '')}: {n[lay].get('note', '')}".strip(": ")])
        body = "\n".join(f"{i + 1}. {p['n']}" + (f" — {p['d']}" if p.get("d") else "")
                         for i, p in enumerate(n.get("phases", [])))
        rid = f"L:{nid}"
        k = {"place": "place", "hub": "hub", "fleet": "fleet"}.get(n.get("kind"), "loop")
        v.add(rid, k, n["name"], None, d=n.get("is"), f=facts, ly=layer_of(n),
              st=(n.get("now") or {}).get("s"), body=body or None,
              m={"tier": n["tier"], "tmin": n["t"][0], "tmax": n["t"][1]} if n.get("t") else {"tier": n["tier"]},
              tg=[n["id"]] + n.get("drivers", []), src="; ".join(n.get("src", [])) or None)
        docs = []
        for s in n.get("src", []):
            path = s.split(" (")[0].split("#")[0].strip()
            if path and ctx.exists(path):
                docs.append(fa.file_id(path))
        if docs:
            v.records[rid].setdefault("r", {})["docs"] = docs
        if n.get("measure"):
            ev = n["measure"].get("event")
            if ev:
                v.records[rid].setdefault("r", {})["measures"] = [f"ev:{ev}"]
    for nid in order:
        n = nodes[nid]
        if n.get("parent"):
            v.place(f"L:{nid}", f"L:{n['parent']}")
    # holes and build orders
    for nid in order:
        n = nodes[nid]
        for i, h in enumerate(n.get("holes", [])):
            v.add(f"L:{nid}#hole{i}", "hole", h["q"][:80], f"L:{nid}", d=h["q"], ly="x",
                  f=[["On layers", h.get("on", "")], ["Proposed fill", h.get("fill", "—")]], st="open")
        if n.get("build"):
            b = n["build"]
            v.add(f"L:{nid}#build", "build", f"Build: {b.get('what', '')[:60]}", f"L:{nid}", d=b.get("what"),
                  st=b.get("s"), f=[["By", b.get("by", "")], ["At", b.get("at", "")], ["Branch", b.get("branch", "")]],
                  who=[f"P:{b['by']}"] if b.get("by") and b["by"] != "Claude" else None)
    # edges between loops
    for e in M["edges"]:
        a, b = f"L:{e['from']}", f"L:{e['to']}"
        if a in v.records and b in v.records:
            name = {"train": "train", "feed": "feeds", "cross": "cross"}.get(e["kind"], e["kind"])
            v.rel(a, name, b, reverse=False)
            back = {"train": "trainedBy", "feeds": "fedBy", "cross": "cross"}[name]
            v.rel(b, back, a, reverse=False)
    # the fleet: vessels > verbs, combos
    fleet_id = "L:fleet" if "L:fleet" in v.records else v.add("L:fleet", "fleet", "The fleet", "L:era") and "L:fleet"
    for vessel in M["fleetOrder"]:
        F = M["fleet"][vessel]
        vid = f"L:vessel/{vessel}"
        games = [g for el in ELEMENTS for g in F.get("games", {}).get(el, [])]
        v.add(vid, "vessel", F.get("label", vessel), fleet_id, x=[f"V:{vessel}"],
              d=F.get("leanWhy"), f=[["Lean", F.get("lean", "")], ["Missing", F.get("missing", "") or "—"],
                                     ["Arenas", ", ".join(F.get("arenas", []))], ["Games", ", ".join(games)]],
              tg=[vessel, F.get("lean", "")])
        for el in ELEMENTS:
            vb = F.get("verbs", {}).get(el)
            if not vb:
                continue
            aid = f"L:verb/{vessel}/{el}"
            v.add(aid, "verb", vb.get("ability", el), vid, x=[f"A:{vessel}/{el}"], d=vb.get("does"),
                  f=[["Element", el], ["Trigger", vb.get("trigger", "")], ["Scales", vb.get("scales", "")]],
                  tg=[el, vessel], m={"tier": 1})
            src = vb.get("source")
            if src and ctx.exists(src):
                v.records[aid].setdefault("r", {})["docs"] = [fa.file_id(src)]

        def add_combo(c, parent, path):
            cid = f"L:combo/{vessel}/{path}"
            gene = c.get("gene") or {}
            facts = [["Chain", " → ".join(f"{s[0]}: {s[1]}" for s in c.get("chain", []))],
                     ["Feel", c.get("feel", "")], ["Drivers", ", ".join(c.get("drivers", []))]]
            if gene:
                facts += [["Gene genome", gene.get("genome", "")], ["Cue", ", ".join(gene.get("cue", []))],
                          ["Done when", gene.get("done", "")], ["Pilot sight", gene.get("sight", "")]]
                facts += [[f"Dial {d[0]}", f"{d[1]} ({d[2]}–{d[3]} {d[4]})"] for d in gene.get("dials", [])]
            v.add(cid, "combo", c["name"], parent, d=c.get("is"), f=facts, ly=layer_of(c) or ("x" if c.get("in") else None),
                  m={"tier": 2, "tmin": c["t"][0], "tmax": c["t"][1]} if c.get("t") else {"tier": 2},
                  tg=[vessel] + [s[0] for s in c.get("chain", [])])
            if gene.get("sight"):
                v.records[cid].setdefault("r", {})["pilots"] = [f"pilot:{gene['sight']}"]
            for j, s in enumerate(c.get("sub", []) or []):
                add_combo(s, cid, f"{path}/{fa.slug(s['name'])}")
        for c in F.get("combos", []):
            add_combo(c, vid, fa.slug(c["name"]))
    # proposals as a lens-able tag on the loops they touch
    touched = {}
    for p in M.get("proposals", []):
        for t in p.get("touches", []):
            touched[f"L:{t}"] = touched.get(f"L:{t}", 0) + 1
    holes = {}
    for rid, r in v.records.items():
        if r["k"] == "hole":
            holes[r["p"]] = holes.get(r["p"], 0) + 1
    v.lens_add("loop-holes", "Open holes", holes, unit="holes", src="Docs/LoopAtlas/model.json")
    v.lens_add("loop-proposals", "Proposals touching", touched, unit="proposals", src="model/proposals.yaml")
    v.lens = "loop-holes"
    return v
