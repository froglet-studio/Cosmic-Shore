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
                       "build": {"label": "Build order", "color": "#f7c948"}, "phase": {"label": "Phase"},
                       "role": {"label": "Role", "color": "#a978f2"}, "kit": {"label": "Kit", "form": "orbit"}},
                status={"signed": "#5bd38a", "built": "#4fc1c6", "part": "#f7c948", "dark": "#e8452c",
                        "queued": "#f7c948", "building": "#58b4f0"},
                rels={"code": "Code", "journeys": "Player journeys", "games": "Game cards that play it", "decidedBy": "Decided by", "feeds": "Feeds", "fedBy": "Fed by", "measures": "Measured by",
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
        for lay, word in (("now", "Current"), ("plan", "Planned"), ("prop", "Proposed")):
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
        # the classic loop map's shape (page: form orbit with steps): the steps of one pass go round the loop's rim,
        # each faster loop hangs off the step it happens in (`at`), the core loop sits in the middle, and the pass count
        # rides on the circle as a badge
        lp = {"tier": n["tier"], "term": tiers.get(n["tier"], {}).get("term", "")}
        if n.get("phases"):
            lp["ph"] = [p["n"] for p in n["phases"]]
            if any(p.get("d") for p in n["phases"]):
                lp["pd"] = [p.get("d", "") for p in n["phases"]]
        if n.get("at") is not None:
            lp["at"] = n["at"]
        if n.get("core"):
            lp["core"] = True
        if n.get("reps"):
            lp["reps"] = str(n["reps"]).replace("-", "–")
        if n.get("drivers"):
            lp["dv"] = n["drivers"]
        v.records[rid]["loop"] = lp
        if n.get("measure"):
            ev = n["measure"].get("event")
            if ev:
                v.records[rid].setdefault("r", {})["measures"] = [f"ev:{ev}"]
    for nid in order:
        n = nodes[nid]
        if n.get("parent"):
            v.place(f"L:{nid}", f"L:{n['parent']}")
    # a round's role and, inside it, the kit of the vessel the reader picks (the page fills `alias` with it), as the
    # classic map drew them: Round > its role (the kit's job in this game, with its own steps) > the vessel's kit
    roles = M.get("roles", {})
    for nid in order:
        n = nodes[nid]
        kk = n.get("kit")
        if not kk or kk not in roles:
            continue
        ro = roles[kk]
        lead = ["Mass", "Space"] if n.get("element") == "Mass-Space" else [n["element"]] if n.get("element") else []
        role_id = f"L:{nid}/role"
        v.add(role_id, "role", ro["name"], f"L:{nid}", d=ro.get("is"), ly=layer_of(n),
              f=[["One pass", fmt_span(ro.get("t"))], ["Passes", f"{ro.get('reps') or '?'} {ro.get('repsOf', '')}".strip()],
                 ["Drivers", ", ".join(ro.get("drivers", []))]],
              m={"tier": 3, "tmin": ro["t"][0], "tmax": ro["t"][1]} if ro.get("t") else {"tier": 3},
              src="Docs/ElementalLoop/PLAYBOOK.md section 1")
        v.records[role_id]["loop"] = {k: val for k, val in {
            "ph": [p["n"] for p in ro.get("phases", [])], "core": True, "tier": 3, "term": "Role",
            "reps": str(ro["reps"]).replace("-", "–") if ro.get("reps") else None, "dv": ro.get("drivers", []),
            "lead": lead}.items() if val not in (None, [])}
        hole_list = [] if kk == "free" else (M.get("roleHoles", []) if kk in ("ms", "cell") else M.get("roleHoles", [])[:1])
        for i, h in enumerate(hole_list):
            v.add(f"{role_id}#hole{i}", "hole", h["q"][:80], role_id, d=h["q"], ly="x",
                  f=[["On layers", h.get("on", "")], ["Proposed fill", h.get("fill", "—")]], st="open")
        v.add(f"L:{nid}/kit", "kit", "Kit", role_id, d=M.get("kit", {}).get("is"),
              f=[["Lead", ", ".join(lead) or "—"]], m={"tier": 2})
        v.records[f"L:{nid}/kit"]["loop"] = {"alias": "L:vessel/{V}", "core": True, "tier": 2, "term": "Kit", "lead": lead}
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
            # one use of the verb, as steps on its rim: the hand-written pass, or else the archetype's (Proposed)
            hand, arch = vb.get("hand") or {}, M.get("archetypes", {}).get(vb.get("arch") or "", {})
            ph = hand.get("phases") or arch.get("phases") or []
            if ph:
                v.records[aid]["loop"] = {"ph": list(ph), "tier": 1, "term": "Verb", "dv": M.get("elementDrivers", {}).get(el, [])}
            src = vb.get("source")
            if src and ctx.exists(src):
                v.records[aid].setdefault("r", {})["docs"] = [fa.file_id(src)]

        def add_combo(c, parent, path):
            cid = f"L:combo/{vessel}/{path}"
            gene = c.get("gene") or {}
            facts = [["Chain", " → ".join(f"{s[0]}: {s[1]}" if s[0] else s[1] for s in c.get("chain", []))],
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
            # the chain as steps on the combo's rim, each coloured by the element it spends (`pe`), and the AI gene
            # it is (VIEWS.md 5.11): what wakes it, when it is done, the dials the gene search tunes
            ch = c.get("chain", [])
            if ch:
                lp = {"ph": [x[1] for x in ch], "pe": [x[0] for x in ch], "tier": 2, "term": "Combo",
                      "dv": c.get("drivers", [])}
                if gene:
                    lp["gene"] = {k: val for k, val in {"g": gene.get("genome", ""), "cue": gene.get("cue", []),
                                                        "done": gene.get("done", ""),
                                                        "dials": [[d[0], d[1], d[2], d[3], d[4]] for d in gene.get("dials", [])]}.items()
                                  if val not in (None, "", [])}
                v.records[cid]["loop"] = lp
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
    # what the Loops view's clock strip and panes need: the tier ladder and the drivers, on the root
    root = v.records["L:era"]
    root.setdefault("loop", {})["tiers"] = [{"i": t["id"], "term": t["term"], "t": t["span"], "is": t.get("is", ""),
                                             "ask": t.get("ask", "")} for t in M["tiers"]]
    # the classic Board, for the bar's Board pane: every proposal and where it stands, and the loops it touches
    root["loop"]["board"] = [{k: val for k, val in {"id": f"I:{pr['id']}", "n": f"{pr['id']} {pr.get('title', '')}".strip(),
                                                    "d": pr.get("what", ""), "s": pr.get("stage") or "proposed",
                                                    "on": [f"L:{t}" for t in pr.get("touches", []) if f"L:{t}" in v.records]}.items()
                              if val not in (None, "", [])} for pr in M.get("proposals", [])]
    journeys(ctx, v, root)
    code_links(ctx, v, M)
    root["loop"]["vessels"] = [[V, M["fleet"][V].get("label", V)] for V in M["fleetOrder"]]
    root["loop"]["vessel"] = M.get("defaultVessel") or M["fleetOrder"][0]
    root["loop"]["drivers"] = [{"id": d["id"], "name": d["name"], "is": d.get("is", "")} for d in M["drivers"]] \
        if isinstance(M["drivers"][0], dict) else []
    return v


LAYER_WORD = {"now": "today", "prop": "with the proposals", "plan": "planned"}


def journeys(ctx, v, root):
    """The six personas walked through the loops (Docs/LoopAtlas/personas/journeys.json, built by loop_journeys.py), for
    the bar's Journeys pane, which plays a walk on the map: root `loop.jn` holds each persona and, per layer, its steps as
    [loop index into `loop.jl`, day, minute, seconds, how it moved (index into `loop.jv`), note, hole] and its fate. Each
    loop a persona passes through also says so in its facts and links the persona (`journeys`)."""
    J = ctx.json("Docs/LoopAtlas/personas/journeys.json", {})
    if not J.get("personas"):
        return
    jl, at, vias, per = [], {}, [], {}
    out = []
    for p in J["personas"]:
        pid = f"persona:{p['id']}"
        lays = {}
        for lay, data in (p.get("layers") or {}).items():
            steps = []
            for s in data.get("steps", []):
                lid = f"L:{s.get('loop')}"
                if lid not in v.records:
                    continue
                if lid not in at:
                    at[lid] = len(jl)
                    jl.append(lid)
                via = s.get("via")
                if via and via not in vias:
                    vias.append(via)
                note = " ".join(str(s.get("note") or "").split())
                steps.append([at[lid], s.get("day", 0), s.get("minute", 0), s.get("dur_s") or 0,
                              vias.index(via) if via else -1, note[:180] or 0, s.get("hole") or 0])
                k = (lid, pid, lay)
                c = per.setdefault(k, [0, s.get("day", 0), 0])
                c[0] += 1
                c[2] += 1 if s.get("hole") else 0
            fate = data.get("fate") or {}
            gone = fate.get("day") is not None
            if gone and steps:  # the loop the persona was in when they left
                k = (jl[steps[-1][0]], pid, lay)
                per[k].append(fate["day"])
            lays[lay] = {"s": steps, "fate": [fate.get("day"), fate.get("why", "")]}
        out.append({"id": pid, "n": p["name"], "who": p.get("who", ""), "dv": p.get("drivers", []),
                    "dev": p.get("device", ""), "L": lays})
    root["loop"]["jn"] = out
    root["loop"]["jl"] = jl
    root["loop"]["jv"] = vias
    names = {p["id"]: p["n"].split(",")[0] for p in out}
    by_loop = {}
    for (lid, pid, lay), c in per.items():
        by_loop.setdefault(lid, []).append((pid, lay, c))
    for lid, rows in by_loop.items():
        r = v.records[lid]
        bits = []
        for pid, lay, c in sorted(rows, key=lambda x: (x[1] != "now", -x[2][0])):
            t = f"{names[pid]} {LAYER_WORD.get(lay, lay)}: {c[0]} step{'s' if c[0] != 1 else ''} from day {c[1]}"
            if c[2]:
                t += f", {c[2]} hole{'s' if c[2] != 1 else ''} hit"
            if len(c) > 3:
                t += f", leaves here on day {c[3]}"
            bits.append(t)
        r.setdefault("f", []).append(["Player journeys", "; ".join(bits)])
        r.setdefault("r", {})["journeys"] = sorted({pid for pid, _, _ in rows})


def code_links(ctx, v, M):
    """A loop's code, as the Code Atlas links it (Docs/LoopAtlas/code/links.yaml, plus the repo paths a loop cites):
    `code` holds file and folder ids (f:, d:), so the panel's Code list opens the Code view at that file."""
    import fnmatch
    import subprocess
    links = ctx.yaml("Docs/LoopAtlas/code/links.yaml", {}) if hasattr(ctx, "yaml") else {}
    if not links:
        try:
            import yaml
            links = yaml.safe_load((fa.REPO / "Docs/LoopAtlas/code/links.yaml").read_text()) or {}
        except Exception:  # noqa: BLE001  no links, no code lists
            links = {}
    try:
        files = subprocess.run(["git", "ls-files", "Assets", "Port", "Tools"], cwd=fa.REPO, capture_output=True,
                               text=True, check=True).stdout.split()
    except Exception:  # noqa: BLE001
        files = []
    dirs = sorted({f.rsplit("/", i)[0] for f in files for i in range(1, f.count("/") + 1)})
    have = set(files) | set(dirs)
    CODE_EXT = (".cs", ".unity", ".prefab", ".asset", ".shader", ".shadergraph", ".compute", ".py", ".ts")
    for n in M["nodes"]:
        rid = f"L:{n['id']}"
        if rid not in v.records:
            continue
        ids = []
        for pat in links.get(n["id"]) or []:
            kind, path = pat[:2], pat[2:]
            if kind not in ("f:", "d:"):
                ids.append(pat)
                continue
            if any(ch in path for ch in "*?["):
                pool = files if kind == "f:" else dirs
                ids += [kind + x for x in fnmatch.filter(pool, path) if not x.endswith(".meta")][:60]
            elif path in have:
                ids.append(("d:" if path in dirs and path not in files else "f:") + path)
        for s in n.get("src", []):
            path = s.split(" (")[0].split("#")[0].strip()
            if path.endswith(CODE_EXT) and path in have:
                ids.append("f:" + path)
        ids = list(dict.fromkeys(ids))[:40]
        if ids:
            have_code = v.records[rid].setdefault("r", {}).setdefault("code", [])
            have_code[:0] = [i for i in ids if i not in have_code]
